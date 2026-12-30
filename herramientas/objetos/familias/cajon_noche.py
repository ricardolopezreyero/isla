# RLR · Isla La Encantada — Ricardo López Reyero
# Familia CAJÓN · lo del buró: leer, dormir bien y amanecer despacio. Se genera con ../fabrica_objetos.py --familia cajon
import math

from .cajon import *  # noqa: F401,F403  (el atlas, los colores y las formas de la familia)

_RLR = "Ricardo López Reyero"


def _portada(titulo, autor, fondo, tinta, k=None, geo=0):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill=fondo)
        if k is not None:
            from PIL import Image, ImageDraw
            im = Image.new("RGB", (int(w * 0.74), int(h * 0.46))); estampa(k)(ImageDraw.Draw(im), *im.size); d._image.paste(im, (int(w * 0.13), int(h * 0.40)))
        elif geo == 1:
            for i in range(9):
                r = w * (0.36 - i * 0.04); d.ellipse([w / 2 - r, h * 0.64 - r, w / 2 + r, h * 0.64 + r], outline=tinta, width=max(2, w // 150))
        elif geo == 2:
            for i in range(12):
                d.arc([w * (0.1 + 0.0 * i), h * (0.42 + i * 0.035), w * 0.9, h * (0.60 + i * 0.035)], 200, 340, fill=tinta, width=max(2, w // 140))
        else:
            for i in range(7):
                for j in range(5):
                    x, y = w * (0.2 + j * 0.15), h * (0.44 + i * 0.075); d.polygon([(x, y - w * 0.03), (x + w * 0.02, y), (x, y + w * 0.03), (x - w * 0.02, y)], fill=tinta)
        d.rectangle([w * 0.05, w * 0.05, w * 0.95, h - w * 0.05], outline=tinta, width=max(2, w // 160))
        y = h * 0.12
        for li in titulo.split("|"):
            T = w * 0.115; f = letra("serif", T)
            while sum(d.textlength(c, font=f) + T * 0.06 for c in li) > w * 0.8:
                T *= 0.94; f = letra("serif", T)
            centra(d, w / 2, y, li, f, tinta, T * 0.06); y += T * 1.15
        centra(d, w / 2, y + h * 0.012, autor, letra("fina_i", w * 0.062), tinta)
        centra(d, w / 2, h * 0.905, "EDICIONES LA ENCANTADA", letra("sans", w * 0.036), tinta, w * 0.008)
    return pinta


def _pagina(cap, lineas):
    def pinta(d, w, h):
        d.rectangle([0, 0, w, h], fill="#f4ecda"); centra(d, w / 2, h * 0.09, cap, letra("fina_i", w * 0.07), "#4a4035"); f = letra("fina", w * 0.047); y = h * 0.21
        for li in lineas:
            d.text((w * 0.11, y), li, font=f, fill="#3b332a"); y += h * 0.040
        d.text((w / 2, h * 0.93), "7", font=f, fill="#7a6c58", anchor="mm")
    return pinta


_LIBROS = {"marea": ("la novela «La marea quieta»", ("LA MAREA|QUIETA", "Inés Montoro", "#1f4a55", "#e8d3a0", 0, 0)), "jardin": ("la novela «El jardín de sal»", ("EL JARDÍN|DE SAL", "Tomás Arrieta", "#ecdfc6", "#7a2f2a", None, 1)),
           "cartas": ("los poemas «Cartas al faro»", ("CARTAS|AL FARO", "Elena Barragán", "#5a1a2a", "#e6c98f", None, 2)), "ballena": ("la novela «Donde duerme la ballena»", ("DONDE DUERME|LA BALLENA", "Julián Ocaña", "#23303f", "#dfe6e2", 5, 0)),
           "volcan": ("los cuentos «Sombra de volcán»", ("SOMBRA|DE VOLCÁN", "Amalia Ruelas", "#3c4a34", "#ead9b0", 2, 0))}
for _k, (_n, (_t, _a, _f, _i, _e, _g)) in _LIBROS.items():
    celda("libro_" + _k, 176, 250, _portada(_t, _a, _f, _i, _e, _g))
celda("pagina_novela", 176, 250, _pagina("Capítulo primero", ["Aquella mañana el mar amaneció", "tan callado que los pescadores", "hablaban en voz baja, como quien", "entra a una casa donde alguien", "duerme. Marina dejó la taza en", "la baranda y contó las olas: siete,", "y luego una más larga que las", "otras, que venía sin prisa desde", "el otro lado del mundo.", "", "—Hoy no se sale —dijo su abuelo,", "y siguió remendando la red con", "hilo azul, porque el azul, decía,", "es el único color que los peces", "no saben ver."]))


@pieza("novela", "", "Con el listón justo donde la dejó el huésped anterior… o donde empieza lo bueno.", "buró", _LIBROS)
def novela(o, d):
    libro(o, 0.128, 0.185, 0.024, "libro_" + next(k for k, v in _LIBROS.items() if v[1] is d), d[2], senal=("#a8323a", "#c79a4a")[d[4] is None], dentro="pagina_novela", ang=155)


@pieza("antifaz_seda", "", "Seda de veintidós momes por los dos lados y elástico forrado: pesa lo mismo que un suspiro.", "buró",
       {"noche": ("el antifaz de seda azul noche", ("#1c2b4a", M_ORO)), "champana": ("el antifaz de seda champaña", ("#d9c2a0", M_ROSA)), "vino": ("el antifaz de seda vino", ("#5a1626", M_ORO))})
def antifaz_seda(o, d):
    c, m = d
    def forma(P):
        P = P.copy(); u = P[:, 0] / 0.1; P[:, 1] = P[:, 1] * (1 - 0.30 * abs(u) ** 2.2) - 0.012 * (abs(P[:, 0]) < 0.022) * (P[:, 1] < 0) * -1.6; return P
    o.mullido(0.198, 0.088, 0.013, "seda", c, r=0.006, n=(8, 5, 1), infla=0.0022, forma=forma)
    P = [(0.099 * math.cos(a), 0.043 * math.sin(a) * (1 - 0.30 * abs(math.cos(a)) ** 2.2), 0.0072) for a in [2 * PI * i / 36 for i in range(36)]]
    o.tubo(P, 0.0014, "seda", 5, "#e8d3a8" if m == M_ORO else "#c98f74", cerrado=True)
    o.tubo(curva([(-0.094, 0.0, 0.006), (-0.060, 0.050, 0.004), (0.0, 0.066, 0.0035), (0.060, 0.050, 0.004), (0.094, 0.0, 0.006)], 5), 0.0042, "seda", 6, c, aplasta=0.4)
    with o.en(0, 0.0, 0.0166):
        volc = arco(0.010, 0, 360, 18); o.tubo([(x, y, 0) for x, y in volc[:-1]], 0.0004, "metal", 4, m, cerrado=True); o.malla([(-0.0055, -0.0025, 0.0004), (0.0055, -0.0025, 0.0004), (0.0013, 0.0052, 0.0004), (-0.0013, 0.0052, 0.0004)], [(0, 1, 2), (0, 2, 3)], "metal", m)


celda("caratula_viaje", 180, 180, caratula("#f6f0df", "#23303a", num="arabes", sub="DESPERTADOR"))


@pieza("reloj_viaje", "el reloj despertador de viaje", "Se cierra como un libro y se abre como una ventana. Va con la hora de la isla.", "buró", gracia="reloj")
def reloj_viaje(o):
    z = estuche(o, 0.082, 0.082, 0.028, "cuero", CUERO, "#e9dcc2", tapa=0.36, ang=118)
    with o.en(0, 0, z):
        bisel(o, 0.066, 0.066, 0.006, "metal", M_ORO, r=0.006, b=0.0015)
        o.revolucion([(0.0305, 0.006), (0.0305, 0.0085), (0.0285, 0.0085), (0.0285, 0.0065)], "metal", 32, M_ORO)
        with o.en(0, 0, 0.0064):
            o.lamina(0.0575, 0.0575, IMP, None, ATLAS.uv("caratula_viaje"))
        manecillas(o, 0.0070, 0.0255, "#23303a")


@pieza("estuche_lentes", "el estuche con lentes de lectura", "Carey y patas de resorte. Alguien pensó en quien olvidó los suyos.", "buró")
def estuche_lentes(o):
    z = estuche(o, 0.162, 0.066, 0.042, "cuero", BOTELLA, "#e8dcc6", tapa=0.42, r=0.012, ang=118)
    with o.en(0, -0.006, z + 0.003):
        for s in (-1, 1):
            o.tubo([(s * 0.034 + 0.024 * math.cos(a) * (1 + 0.08 * math.cos(3 * a) * s), 0.019 * math.sin(a), 0.003) for a in [2 * PI * i / 22 for i in range(22)]], 0.0019, "brillo", 6, "#6a3a1a", cerrado=True)
            with o.en(s * 0.034, 0, 0.003):
                o.revolucion([(0.023, 0), (0.012, 0.0014), (0, 0.0018)], "cristal", 20, sy=0.8)
            o.tubo([(s * 0.058, 0.004, 0.003), (s * 0.060, 0.012, 0.004), (s * 0.052, 0.0205, 0.006), (-s * 0.034, 0.0215 + (0.003 if s > 0 else 0), 0.006 + (0.0032 if s > 0 else 0)), (-s * 0.052, 0.014, 0.006 + (0.0032 if s > 0 else 0))], 0.0015, "brillo", 5, "#6a3a1a")
        o.tubo([(-0.011, 0.004, 0.003), (0, 0.0085, 0.0045), (0.011, 0.004, 0.003)], 0.0015, "metal", 5, M_ORO)


celda("et_crema", 150, 150, etiqueta("CREMA|DE MANOS", "flor de azahar", "#f7efe2", "#7a4a2f"))


@pieza("crema_manos", "la crema de manos", "Karité, miel de la isla y flor de azahar. Un tubo de aluminio que se va enrollando como los de antes.", "buró")
def crema_manos(o):
    L = 0.105
    def f(u, v):
        a = 2 * PI * u; k = v ** 1.4; rx = 0.0155 + 0.0055 * k; rz = 0.0155 * (1 - k) + 0.0009
        return (rx * math.cos(a), -0.035 + L * v, 0.0155 * (1 - k) + 0.0012 * k + rz * math.sin(a))
    o.rejilla(f, 22, 8, "satinado", "#f3e8d6", voltea=True)
    with o.en(0, -0.035 + L - 0.004, 0):
        for i in range(2):
            losa(o, -0.0212, 0.0212, -0.004 - i * 0.006, 0.001 - i * 0.006, 0.0002, 0.0036 + i * 0.0006, "satinado", "#e6d8c0", r=0.0012)
    with o.en(0, -0.035, 0.0155, rx=90):
        o.cilindro(0.0155, 0.003, "metal", 18, M_ORO, fondo=True); o.cilindro(0.0118, 0.020, "metal", 16, M_ORO, r2=0.0108, bisel=0.0012)
    P = lambda u, v: f(0.25 + (0.5 - u) * 0.34, 0.10 + v * 0.62)
    o.rejilla(lambda u, v: (P(u, v)[0], P(u, v)[1], P(u, v)[2] + 0.0004), 8, 6, IMP, None, uv=ATLAS.uv("et_crema"))


celda("et_bruma", 130, 170, etiqueta("BRUMA|DE ALMOHADA", "lavanda y cedro", "#f4f0e8", "#2c3a5a"))


@pieza("bruma_lavanda", "la bruma de almohada", "Lavanda y cedro blanco. Dos toques en la almohada y el día se queda afuera.", "buró", gracia="rocia", sale=(0, -0.012, 0.121), sonido="rocio", acostada=True)
def bruma_lavanda(o):
    frasco(o, 0.0205, 0.098, "#8fa0c0", "#c9c6e0", hombro=0.5, cuello=0.45, nivel=0.82); en_faja(o, 0.0205, 0.018, 0.070, "et_bruma", -158, -22, 12)
    with o.en(0, 0, 0.096):
        o.cilindro(0.0115, 0.013, "metal", 16, M_ORO, bisel=0.001); o.cilindro(0.0042, 0.018, "metal", 10, M_ORO)
        with parte(o, "boton", (0, 0, 0.018), corre=(0, 0, -0.004)):
            with o.en(0, 0, 0.018):
                o.cilindro(0.0082, 0.013, "metal", 14, M_ORO, bisel=0.0015)
                with o.en(0, -0.0078, 0.007, rx=90):
                    o.cilindro(0.0016, 0.0012, "mate", 8, "#1c1c1c")


@pieza("tapones_oido", "la cajita con tapones para los oídos", "Cera y algodón, en su lata dorada. Para quien no perdona ni al mar.", "buró")
def tapones_oido(o):
    o.revolucion([(0, 0), (0.0235, 0), (0.0240, 0.001), (0.0240, 0.011), (0.0232, 0.011), (0.0232, 0.002), (0, 0.002)], "metal", 24, M_ORO)
    with o.en(0, 0, 0.002):
        o.cilindro(0.0228, 0.004, "terciopelo", 20, MARINO, bisel=0.001)
    for s in (-1, 1):
        with o.en(s * 0.0095, s * 0.002, 0.0098, rx=90, rz=s * 24):
            o.revolucion([(0, -0.009), (0.0048, -0.0085), (0.0052, -0.003), (0.0036, 0.006), (0.0014, 0.009), (0, 0.0092)], "cera", 12, "#f0c9a8")
    with parte(o, "tapa", (0, 0.024, 0.011), (1, 0, 0), -105):
        with o.en(0, 0, 0.011):
            o.revolucion([(0.0245, -0.003), (0.0245, 0.0055), (0.0235, 0.0068), (0.012, 0.0074), (0, 0.0076)], "metal", 26, M_ORO); o.revolucion([(0.0238, 0.0055), (0.0238, -0.003)], "metal", 26, M_ORO); o.revolucion([(0, 0.0060), (0.0236, 0.0055)], "metal", 22, "#c79a4c")
            o.revolucion([(0.0150, 0.0074), (0.0155, 0.0080), (0.0160, 0.0073)], "metal", 24, "#f2cf86")


@pieza("cargador_piel", "el cargador con funda de piel", "Todos los cables del mundo en uno, y ninguno enredado.", "buró")
def cargador_piel(o):
    with o.en(-0.026, 0.0, 0):
        bisel(o, 0.044, 0.050, 0.026, "cuero", CAMEL, r=0.008, b=0.003); puntadas(o, rect_redondo(0.037, 0.043, 0.006, 3), z=0.0262)
        for s in (-1, 1):
            with o.en(s * 0.009, 0.025, 0.013, rx=-90):
                o.cilindro(0.0021, 0.015, "metal", 8, M_ORO, bisel=0.0008)
    P = []
    for i in range(70):
        a = i / 69 * 2 * PI * 3.4; r = 0.0195 + 0.0014 * math.sin(i * 0.7); P.append((0.027 + r * math.cos(a) * 0.95, 0.002 + r * 1.35 * math.sin(a), 0.0028 + 0.0045 * (i / 69) * 2 + 0.0010 * math.sin(a * 2)))
    o.tubo(P, 0.0019, "textil", 6, "#d9cbb0")
    with o.en(0.027, 0.029, 0.007, rz=0):
        o.mullido(0.014, 0.020, 0.013, "cuero", CAMEL, r=0.004, n=(2, 2, 1))
    with o.en(0.0455, -0.012, 0.0125, rz=8):
        losa(o, -0.0035, 0.0035, -0.010, 0.004, -0.002, 0.003, "metal", M_ORO, r=0.001); losa(o, -0.0025, 0.0025, 0.004, 0.011, -0.001, 0.0018, "metal", M_PLATA)


celda("et_balsamo", 120, 120, etiqueta("BÁLSAMO", "cacao y menta", "#20423a", "#ecd9a8", "#d9b36a", t=0.12))


@pieza("balsamo_labios", "el bálsamo de labios", "Cacao, menta y cera de las abejas del jardín.", "buró")
def balsamo_labios(o):
    o.revolucion([(0, 0), (0.0195, 0), (0.020, 0.0008), (0.020, 0.009), (0.0190, 0.009), (0.0190, 0.0075), (0, 0.0072)], "metal", 24, M_PLATA, )
    o.revolucion([(0.0189, 0.0076), (0.014, 0.0080), (0.006, 0.0074), (0, 0.0078)], "cera", 20, "#f1e2b4")
    with parte(o, "tapa", (0.021, 0, 0.009), corre=(0.030, 0.006, 0.004)):
        with o.en(0, 0, 0.0092):
            o.revolucion([(0.0205, -0.004), (0.0205, 0.0052), (0.0197, 0.0060), (0, 0.0060)], "metal", 26, M_PLATA)
            o.revolucion([(0, 0.0040), (0.0198, 0.0040), (0.0198, -0.004)], "metal", 20, "#b9b9b6")
            with o.en(0, 0, 0.0062):
                o.lamina(0.0275, 0.0275, IMP, None, ATLAS.uv("et_balsamo"))


@pieza("caja_musica", "la caja de música", "Nogal y latón. Toca un son costeño que nadie recuerda quién escribió.", "buró", gracia="suena", sale=(0.0, 0.0, 0.05), sonido="cajita")
def caja_musica(o):
    z = estuche(o, 0.096, 0.076, 0.048, "madera_obj", NOGAL, "#6a1a2a", tapa=0.24, ang=105, r=0.003)
    losa(o, -0.040, 0.040, -0.030, 0.030, z, z + 0.0025, "metal", M_ORO, r=0.0008)
    with parte(o, "gira", (-0.008, 0.006, z + 0.010), (1, 0, 0), 0):
        with o.en(-0.030, 0.006, z + 0.0115, ry=90):
            o.cilindro(0.0078, 0.044, "metal", 20, "#c99a4a", fondo=True, bisel=0.0008)
            for i in range(26):
                a, zz = i * 2.399, 0.003 + (i * 0.618 % 1) * 0.038
                with o.en(0.0078 * math.cos(a), 0.0078 * math.sin(a), zz):
                    o.esfera(0.00075, "metal", 5, 3, "#f4d48a")
    for i in range(18):
        x = -0.027 + i * 0.0023; l = 0.013 + i * 0.0003
        losa(o, x, x + 0.0018, -0.018 - l * 0.4, -0.0025, z + 0.0090, z + 0.0098, "metal", M_PLATA)
    losa(o, -0.030, 0.017, -0.027, -0.018, z + 0.0025, z + 0.0096, "metal", "#9a9a98", r=0.001)
    for s in (-1, 1):
        losa(o, *sorted((-0.008 + s * 0.0235, -0.008 + s * 0.0255)), 0.001, 0.011, z + 0.0025, z + 0.017, "metal", M_ORO)
    with o.en(0.028, 0.004, z + 0.0025):
        o.cilindro(0.0092, 0.013, "metal", 18, M_ORO, bisel=0.002)


@pieza("linterna_laton", "la linterna de latón", "Chiquita y pesada. Para bajar a la playa a ver las estrellas sin despertar a nadie.", "buró", gracia="prende", sonido="clic")
def linterna_laton(o):
    with o.en(-0.055, 0, 0.0128, ry=90):
        o.revolucion([(0, 0), (0.0080, 0), (0.0090, 0.001), (0.0090, 0.012), (0.0084, 0.013), (0.0084, 0.016)] + [(0.0084 + 0.0007 * (i % 2), 0.018 + i * 0.0016) for i in range(24)] + [(0.0084, 0.058), (0.0084, 0.074), (0.0125, 0.084), (0.0128, 0.085), (0.0128, 0.108), (0.0120, 0.110), (0.0112, 0.110)], "metal", 20, M_BRONCE, suave=30)
        o.revolucion([(0.0112, 0.110), (0.0040, 0.097), (0, 0.096)], "metal", 18, M_PLATA)
        with parte(o, "foco", (0, 0, 0.1085)):
            o.revolucion([(0.0112, 0.1085), (0, 0.1092)], "luz_pantalla", 18, "#6a6250")
        with o.en(0.0084, 0, 0.066, ry=90):
            o.cilindro(0.0030, 0.0018, "metal", 10, M_ORO, bisel=0.0005)


@pieza("abanico_seda", "", "Varillas de sándalo y seda pintada: huele a madera cuando se abre.", "buró",
       {"mar": ("el abanico de seda verde mar", ("#2b7a78", "#e8d6a0")), "coral": ("el abanico de seda coral", ("#c65a44", "#f3e2c4"))}, gracia="abanico")
def abanico_seda(o, d):
    n = 17
    for i in range(n):
        cab = i in (0, n - 1)
        with parte(o, "varilla", (0.105, 0, 0), (0, 0, 1), -(i / (n - 1) - 0.5) * 142):
            z = 0.0012 + i * 0.00078
            o.malla([(0.112, -0.004, z), (0.112, 0.004, z), (0.0, 0.0085, z), (-0.120, 0.0105 if cab else 0.0060, z), (-0.120, -0.0105 if cab else -0.0060, z), (0.0, -0.0085, z)], [(0, 1, 2), (0, 2, 5), (5, 2, 3), (5, 3, 4)], "madera_obj", HAYA if not cab else "#8a5a30")
            if i < n - 1:                                           # el paño entre varilla y varilla: plegado, es del ancho de la varilla
                z += 0.0004
                o.malla([(-0.022, -0.0148, z + 0.0002), (-0.022, 0.0148, z - 0.0001), (-0.122, 0.0165, z - 0.0001), (-0.122, -0.0165, z + 0.0002)], [(0, 1, 2), (0, 2, 3)], "seda", d[0] if i % 2 else tuple(c * 0.93 for c in _rgb(d[0])))
                o.malla([(-0.118, -0.0163, z + 0.0004), (-0.118, 0.0163, z), (-0.122, 0.0165, z), (-0.122, -0.0165, z + 0.0004)], [(0, 1, 2), (0, 2, 3)], "seda", d[1])
    with o.en(0.105, 0, -0.0002):
        o.cilindro(0.0036, 0.0160, "metal", 12, M_ORO, bisel=0.001)
    o.tubo(curva([(0.108, 0, 0.004), (0.1125, -0.006, 0.0022), (0.108, -0.013, 0.0016), (0.100, -0.0165, 0.0016)], 4), 0.0008, "seda", 5, d[1])


def _rgb(c):
    return tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))


@pieza("aceite_sueno", "el aceite para dormir", "Una gota en cada muñeca: manzanilla, sándalo y naranja amarga.", "buró", mano="pie", acostada=True)
def aceite_sueno(o):
    frasco(o, 0.0115, 0.060, "#8a5420", "#7a4a18", hombro=0.6, cuello=0.6, nivel=0.9, seg=16); en_faja(o, 0.0115, 0.012, 0.042, "et_aceite", -165, -15, 10)
    with o.en(0, 0, 0.059):
        o.cilindro(0.0085, 0.024, "madera_obj", 16, NOGAL, bisel=0.0018)


celda("et_aceite", 110, 110, etiqueta("SUEÑO", "aceite de noche", "#f1e8d5", "#5a3a1c", t=0.15))


@pieza("mentas_lata", "la lata de mentas", "Menta fuerte y una pizca de sal. Una antes de dormir; dos, si hay que confesar algo.", "buró")
def mentas_lata(o):
    z = estuche(o, 0.074, 0.048, 0.017, "metal", "#e9dfc8", "#f4eedf", tapa=0.35, ang=120, r=0.008, g=0.0009, forro_mat="papel", bot=False)
    for i in range(6):
        for j in range(4):
            with o.en(-0.028 + i * 0.0112 + 0.001 * math.sin(i * 7 + j), -0.0155 + j * 0.0104 + 0.001 * math.cos(i * 3 + j * 5), z - 0.0005, rx=6 * math.sin(i + j * 2), ry=6 * math.cos(i * 2 + j)):
                o.revolucion([(0, 0), (0.0038, 0.0002), (0.0046, 0.0015), (0.0038, 0.0032), (0, 0.0038)], "mate", 10, "#fbfaf4")


celda("et_mentas", 190, 122, etiqueta("MENTAS DE SAL", "hechas en la isla", "#1f5a52", "#f1e2b8", "#d9b36a", sello=True, t=0.09))


@pieza("audifonos_estuche", "los audífonos en su estuche", "Traen puesta una lista con ocho horas de olas. Sin comerciales.", "buró")
def audifonos_estuche(o):
    z = estuche(o, 0.062, 0.046, 0.025, "brillo", "#efeae0", "#2a2a2c", tapa=0.42, ang=100, r=0.012, bot=False)
    for s in (-1, 1):
        with o.en(s * 0.0135, 0.002, z + 0.0005, rx=16):
            o.tubo([(0, 0.006, 0.0052), (0, -0.002, 0.0050), (0, -0.0135, 0.0040)], [0.0050, 0.0036, 0.0027], "brillo", 12, "#f7f3ea")
            with o.en(0, 0.006, 0.0004):
                o.esfera(0.0068, "brillo", 14, 8, "#f7f3ea", sz=0.84)
            with o.en(0, 0.006, 0.0114):
                o.cilindro(0.0030, 0.0007, "metal", 12, M_ORO, bisel=0.0002)


@pieza("calcetines_cachemira", "", "Cachemira de dos cabos, para las noches de aire fresco en la terraza.", "buró", {"hueso": ("los calcetines de cachemira hueso", "#e7dcc6"), "gris": ("los calcetines de cachemira gris", "#8d8f90"), "azul": ("los calcetines de cachemira azul", "#3b4f6a")})
def calcetines_cachemira(o, c):
    for s, z in ((-1, 0), (1, 0.021)):
        with o.en(0.002 * s, 0, z, rz=s * 1.5):
            o.mullido(0.092, 0.180, 0.022, "rizo", c, r=0.0105, n=(4, 6, 1), arruga=0.0016, semilla=s + 3, infla=0.0015)
            for k in range(9):
                with o.en(-0.0368 + k * 0.0092, 0.060, 0.0232):
                    o.mullido(0.0062, 0.050, 0.0009, "rizo", c, r=0.0007, n=(1, 1, 1), fondo=False)
    with o.en(0, -0.012, 0):
        marco = [(0.0475 * math.cos(a), 0.0235 + 0.0235 * math.sin(a)) for a in [2 * PI * i / 28 for i in range(28)]]
        o.rejilla(lambda u, v: (0.0485 * max(-1, min(1, 1.35 * math.cos(2 * PI * u))), (v - 0.5) * 0.028, 0.0222 + 0.0236 * max(-1, min(1, 1.35 * math.sin(2 * PI * u)))), 28, 1, "papel", "#f3ead6", voltea=True)
        with o.en(0, 0, 0.0462):
            o.lamina(0.026, 0.026, IMP, None, ATLAS.uv("sello_oro"))


celda("sello_oro", 120, 120, lambda d, w, h: (d.rectangle([0, 0, w, h], fill="#f3ead6"), volcan(d, w / 2, h / 2, w * 0.36)))


@pieza("tarjeta_noches", "la tarjeta de buenas noches", "«Que el mar le cuente algo bonito.» Firma: todo el equipo de la isla.", "buró")
def tarjeta_noches(o):
    bisel(o, 0.122, 0.086, 0.0016, "papel", "#d9c7a2", r=0.0015, b=0.0003)
    with o.en(0.002, 0.003, 0.0018, rz=-4):
        bisel(o, 0.108, 0.072, 0.0010, "papel", "#fbf7ec", r=0.0010, b=0.0003)
        with o.en(0, 0, 0.00115):
            o.lamina(0.106, 0.070, IMP, None, ATLAS.uv("tarjeta_noches"))
    with o.en(0.050, -0.032, 0.0022):
        o.revolucion([(0.0095, 0), (0.0100, 0.0012), (0.0085, 0.0022), (0.0072, 0.0016), (0, 0.0016)], "brillo", 18, "#7a1a24")


def _noches(d, w, h):
    d.rectangle([0, 0, w, h], fill="#fbf7ec"); volcan(d, w / 2, h * 0.20, h * 0.11); centra(d, w / 2, h * 0.36, "Buenas noches", letra("cursiva", h * 0.17), "#23303a")
    for i, t in enumerate(("Que el mar le cuente", "algo bonito.")):
        centra(d, w / 2, h * (0.62 + i * 0.11), t, letra("fina_i", h * 0.085), "#5a5040")


celda("tarjeta_noches", 220, 146, _noches)


@pieza("piedras_calma", "la bolsita de piedras de la calma", "Cinco piedras del arroyo. Se escoge una, se aprieta y se deja pasar el rato.", "buró")
def piedras_calma(o):
    with o.en(-0.018, 0.010, 0, rz=12):
        def forma(P):
            P = P.copy(); k = (P[:, 1] / 0.075 + 0.5).clip(0, 1); P[:, 0] *= 1 - 0.42 * k ** 3; P[:, 2] *= 1 - 0.25 * k; return P
        o.mullido(0.070, 0.075, 0.021, "terciopelo", "#5a6a4a", r=0.010, n=(5, 5, 1), arruga=0.0016, infla=0.002, forma=forma)
        o.tubo(curva([(-0.022, 0.026, 0.010), (-0.030, 0.012, 0.016), (-0.018, 0.004, 0.023), (0.004, 0.010, 0.023)], 4), 0.0010, "seda", 5, "#d9b36a")
    for x, y, r, c, sy in ((0.028, -0.022, 0.0125, "#7d8a86", 0.75), (0.044, 0.004, 0.0105, "#b98f78", 0.8), (0.018, -0.040, 0.0100, "#3a4648", 0.85), (0.046, -0.034, 0.0090, "#d9cfc0", 0.8), (0.034, 0.026, 0.0085, "#5f7a6a", 0.9)):
        with o.en(x, y, 0, rz=x * 2000):
            o.esfera(r, "brillo", 14, 8, c, sy=sy, sz=0.55)


@pieza("separador_laton", "el separador de latón", "Una pluma de pelícano recortada en latón, delgada como la hoja que marca.", "buró")
def separador_laton(o):
    P = [(0.0, -0.062), (0.007, -0.040), (0.0105, -0.010), (0.0115, 0.020), (0.0085, 0.044), (0.0, 0.060), (-0.0085, 0.044), (-0.0115, 0.020), (-0.0105, -0.010), (-0.007, -0.040)]
    o.extrusion(curva(P, 3, cerrada=True), 0.0009, "metal", M_ORO, bisel=0.0002, fondo=True); o.tubo([(0, -0.066, 0.0010), (0, 0.058, 0.0012)], 0.0007, "metal", 5, "#c08f42")
    for i in range(9):
        y = -0.036 + i * 0.0095
        for s in (-1, 1):
            o.tubo([(0, y, 0.0011), (s * 0.0088 * math.sin(PI * (i + 1.5) / 11), y + 0.007, 0.0011)], 0.00028, "metal", 4, "#9a6f30")
    o.tubo(curva([(0, -0.064, 0.001), (0.005, -0.070, 0.0014), (0.002, -0.076, 0.0012), (-0.006, -0.079, 0.0012)], 4), 0.0009, "seda", 5, "#23485a")


@pieza("libreta_piel", "", "Hojas de algodón y pasta cosida a mano. La primera página ya dice «Lo que no quiero olvidar».", "buró",
       {"camel": ("la libreta de piel camel", (CAMEL, "#e9d3a8")), "marino": ("la libreta de piel azul", (MARINO, "#c9b48a")), "verde": ("la libreta de piel verde", (BOTELLA, "#d9b36a"))})
def libreta_piel(o, d):
    w, l, h = 0.096, 0.140, 0.016
    bisel(o, w, l, 0.002, "cuero", d[0], r=0.006, b=0.0008); losa(o, -w / 2 + 0.002, w / 2 - 0.003, -l / 2 + 0.003, l / 2 - 0.003, 0.002, h - 0.0024, "papel", "#efe4cb", r=0.001)
    with o.en(0, 0, h - 0.0022):
        o.lamina(w - 0.007, l - 0.007, IMP, None, ATLAS.uv("hoja_libreta"))
    o.rejilla(lambda u, v: (-w / 2 - 0.002 * math.sin(PI * u), (v - 0.5) * (l - 0.006), u * h), 6, 1, "cuero", d[0], voltea=True)
    with parte(o, "tapa", (-w / 2, 0, h - 0.002), (0, 1, 0), -158):
        with o.en(0, 0, h - 0.0018):
            bisel(o, w, l, 0.0022, "cuero", d[0], r=0.006, b=0.0009); puntadas(o, rect_redondo(w - 0.007, l - 0.007, 0.004, 3), d[1], z=0.00225)
            with o.en(0.026, -0.052, 0.0023):
                o.extrusion(circulo(0.0062, 18), 0.0003, "metal", M_ORO)
    with parte(o, "elastico", (0, 0, 0), corre=(0.020, 0, 0), tarda=0.0):
        losa(o, w / 2 - 0.0135, w / 2 - 0.0095, -l / 2 - 0.0006, l / 2 + 0.0006, h + 0.0004, h + 0.0011, "textil", d[1])
        for s in (-1, 1):
            losa(o, w / 2 - 0.0135, w / 2 - 0.0095, *sorted((s * (l / 2 + 0.0004), s * (l / 2 + 0.0011))), 0.0, h + 0.0011, "textil", d[1])


def _hoja_libreta(d, w, h):
    d.rectangle([0, 0, w, h], fill="#f7efdc")
    for i in range(18):
        y = h * (0.14 + i * 0.045); d.line([w * 0.08, y, w * 0.93, y], fill="#d9cdb2", width=2)
    f = letra("mano", h * 0.044)
    for i, t in enumerate(("Lo que no quiero olvidar:", "", "— el olor del pasillo cuando llueve", "— las tortillas del desayuno", "— que aquí nadie corre")):
        d.text((w * 0.10, h * (0.097 + i * 0.045)), t, font=f, fill="#2c3f6a")


celda("hoja_libreta", 170, 246, _hoja_libreta)


@pieza("pluma_fuente", "", "Laca, punto de oro y carga de émbolo. Escribe sola cuando hay algo que decir.", "escritorio",
       {"noche": ("la pluma fuente azul noche", (NOCHE, M_ORO)), "carey": ("la pluma fuente de carey", ("#5a2c12", M_ORO)), "marfil": ("la pluma fuente marfil", ("#ece0c4", M_ROSA))})
def pluma_fuente(o, d):
    c, m = d
    with o.en(-0.070, 0, 0.0072, ry=90):
        o.revolucion([(0, 0), (0.0042, 0.0006), (0.0052, 0.004), (0.0060, 0.020), (0.0064, 0.045), (0.0064, 0.070), (0.0058, 0.0735), (0.0055, 0.078)], "brillo", 18, c); o.revolucion([(0.0066, 0.066), (0.0067, 0.0675), (0.0066, 0.069)], "metal", 18, m)
        o.revolucion([(0.0046, 0.076), (0.0043, 0.090), (0.0046, 0.0945), (0.0036, 0.0955)], "brillo", 14, "#17181c")
        with o.en(0, 0, 0.0945):
            o.malla([(0.0018, -0.0034, 0), (0.0018, 0.0034, 0), (0.0026, 0.0040, 0.009), (0.0020, 0.0, 0.0215), (0.0026, -0.0040, 0.009), (0.0031, 0, 0.003)], [(0, 5, 4), (5, 1, 2), (4, 5, 3), (5, 2, 3)], "metal", m)
            with o.en(0.0009, 0, 0.003):
                o.esfera(0.0022, "brillo", 6, 4, "#17181c", sz=2.2)
        with parte(o, "tapon", (0, 0, 0.1), corre=(0, 0, 0.050)):
            o.revolucion([(0.0070, 0.0790), (0.0074, 0.0795), (0.0074, 0.118), (0.0068, 0.134), (0.0050, 0.1375), (0, 0.1385)], "brillo", 18, c); o.revolucion([(0.0062, 0.0790), (0.0070, 0.0790)], "brillo", 14, c)
            for z in (0.0815, 0.0855):
                o.revolucion([(0.0075, z), (0.0077, z + 0.001), (0.0075, z + 0.002)], "metal", 18, m)
            with o.en(0.0078, 0, 0.096):
                o.tubo([(0.0016, 0, 0.000), (0.0030, 0, 0.002), (0.0026, 0, 0.012), (0.0018, 0, 0.034), (0.0004, 0, 0.0385), (-0.0030, 0, 0.0390)], [0.0016, 0.0015, 0.0014, 0.0017, 0.0017, 0.0012], "metal", 6, m, aplasta=0.6)
