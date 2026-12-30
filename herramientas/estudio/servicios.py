# RLR · Isla La Encantada — Ricardo López Reyero
# RED DE SERVICIOS de cada edificio: qué máquina va en qué lugar y qué línea (agua, luz, aire, drenaje, datos) sale de cuál y
# llega a cuál. Es el ÚNICO lugar donde se decide; de aquí leen los tres que lo usan:
#   · herramientas/objetos/conjuntos/maquinas.py   dibuja las máquinas, los tubos, sus soportes, válvulas y letreros
#   · herramientas/estudio/azoteas.py              hace los patios, celosías y techos, y declara las anclas
#   · herramientas/pruebas/servicios.cjs           revisa que cada línea conecte en sus dos puntas (data/servicios.json)
# No usa Blender. Marco local de cada edificio: x derecha, y frente, z arriba, en metros; giros en grados, antihorario.
#   python3 herramientas/estudio/servicios.py            → revisa y escribe data/servicios.json
import json
import math
import pathlib
import sys

_RLR = "Ricardo López Reyero"
RAIZ = pathlib.Path(__file__).resolve().parents[2]
SAL = RAIZ / "data" / "servicios.json"

# ── Líneas: color del tubo, letrero, diámetro exterior (m) y cada cuánto lleva soporte (m) ───────────────────────────────────
# Colores a la manera de una planta bien llevada: verde = agua, azul = agua helada, rojo = incendio, café = drenaje, gris = pluvial y
# canalización eléctrica, morado = agua tratada. El aislado va forrado de aluminio y lleva una faja del color de lo que conduce.
LINEAS = {
    "fria": dict(c="#2f7d4f", t="AGUA FRÍA", d=0.040, paso=1.6),
    "caliente": dict(c="#c9572b", t="AGUA CALIENTE", d=0.055, paso=1.6, aislado=True),
    "caliente_ret": dict(c="#dd8a4e", t="RETORNO CALIENTE", d=0.050, paso=1.6, aislado=True),
    "helada": dict(c="#1f6fb4", t="AGUA HELADA IDA", d=0.110, paso=2.2, aislado=True),
    "helada_ret": dict(c="#57a3d6", t="AGUA HELADA RETORNO", d=0.110, paso=2.2, aislado=True),
    "refri": dict(c="#23272a", t="REFRIGERANTE", d=0.046, paso=1.4, par=0.055),
    "alberca_suc": dict(c="#d8d9d4", t="SUCCIÓN ALBERCA", d=0.063, paso=1.4, banda="#1f6fb4"),
    "alberca_ret": dict(c="#d8d9d4", t="RETORNO ALBERCA", d=0.063, paso=1.4, banda="#1f9aa0"),
    "dosis": dict(c="#e6d9a0", t="DOSIFICACIÓN", d=0.012, paso=0.6),
    "mar": dict(c="#3d8f8a", t="AGUA DE MAR", d=0.160, paso=2.5),
    "salmuera": dict(c="#7c8f4a", t="SALMUERA", d=0.110, paso=2.2),
    "tratada": dict(c="#7a4d9a", t="AGUA TRATADA · RIEGO", d=0.063, paso=1.8),
    "drenaje": dict(c="#7a5236", t="DRENAJE", d=0.100, paso=1.8, pend=0.02),
    "pluvial": dict(c="#8d9496", t="PLUVIAL", d=0.100, paso=1.8, pend=0.015),
    "condensado": dict(c="#c4c7c6", t="CONDENSADO", d=0.032, paso=1.2, pend=0.015),
    "incendio": dict(c="#b3271e", t="RED CONTRA INCENDIO", d=0.114, paso=2.4),
    "fuerza": dict(c="acero_cepillado", t="FUERZA 220 V", d=0.032, paso=1.5),
    "alimentador": dict(c="acero_cepillado", t="ALIMENTADOR", d=0.075, paso=1.8),
    "solar": dict(c="#26282a", t="SOLAR CC", d=0.034, paso=1.2),
    "datos": dict(c="#c98a1c", t="DATOS", d=0.027, paso=1.5),
    "aire": dict(c="acero_cepillado", t="AIRE", d=0.45, paso=2.4, ducto=True),
    "extraccion": dict(c="acero_cepillado", t="EXTRACCIÓN", d=0.36, paso=2.4, ducto=True),
    "diesel": dict(c="#d9a520", t="DIÉSEL", d=0.034, paso=1.4),
}

# ── Máquinas: medida (x, y, z) y bocas {nombre: (x, y, z, hacia)} en el marco de la máquina (frente +Y, base en z = 0) ────────────
# `aspas` = rejillas donde gira un ventilador: (x, y, z, radio, eje).   `suena` = (tipo, volumen, radio en metros) de su zumbido.
MAQ = {
    "chiller": dict(m=(5.0, 2.2, 2.35), b=dict(ida=(2.5, -0.4, 0.55, "+x"), ret=(2.5, 0.4, 0.55, "+x"), fuerza=(-2.5, 0.55, 0.62, "-x")),
                    aspas=[(x, y, 2.33, 0.40, "z") for x in (-1.80, -0.60, 0.60, 1.80) for y in (-0.52, 0.52)], suena=("chiller", 0.6, 20)),
    "condensadora": dict(m=(0.95, 0.42, 1.35), b=dict(refri=(0.475, -0.09, 0.17, "+x"), fuerza=(0.475, -0.09, 0.46, "+x")),
                         aspas=[(-0.09, 0.20, 0.37, 0.235, "y"), (-0.09, 0.20, 0.96, 0.235, "y")], suena=("compresor", 0.5, 11)),
    "bomba_calor": dict(m=(0.95, 0.42, 0.85), b=dict(fria=(0.475, -0.10, 0.14, "+x"), caliente=(0.475, -0.10, 0.36, "+x"), fuerza=(0.475, -0.10, 0.60, "+x")),
                        aspas=[(-0.09, 0.20, 0.43, 0.27, "y")], suena=("compresor", 0.42, 10)),
    "unidad_frio": dict(m=(1.05, 0.72, 0.72), b=dict(refri=(0.525, -0.10, 0.20, "+x"), fuerza=(0.525, 0.20, 0.35, "+x")),
                        aspas=[(-0.10, 0.345, 0.40, 0.25, "y")], suena=("compresor", 0.45, 10)),
    "manejadora": dict(m=(2.6, 1.2, 1.35), b=dict(ida=(0.35, 0.60, 0.34, "+y"), ret=(0.60, 0.60, 0.62, "+y"), condensado=(0.05, 0.60, 0.14, "+y"), aire=(-1.30, 0, 0.74, "-x"),
                       toma=(1.30, 0, 0.74, "+x"), fuerza=(-0.75, 0.60, 1.05, "+y")), suena=("motor", 0.42, 11)),
    "extractor": dict(m=(0.76, 0.76, 0.62), b=dict(aire=(0, 0, 0, "-z"), fuerza=(0.31, 0, 0.12, "+x")), suena=("motor", 0.26, 8)),
    "extractor_cocina": dict(m=(1.05, 1.05, 1.15), b=dict(aire=(0, 0, 0, "-z"), fuerza=(0.45, 0, 0.30, "+x")), suena=("motor", 0.45, 13)),
    "bomba_par": dict(m=(1.70, 1.30, 1.05), b=dict(suc=(-0.85, 0, 0.34, "-x"), des=(0.85, 0, 0.92, "+x"), fuerza=(0, -0.65, 0.45, "-y")), suena=("motor", 0.45, 11)),
    "bomba": dict(m=(0.78, 0.34, 0.46), b=dict(suc=(-0.39, 0, 0.22, "-x"), des=(-0.22, 0, 0.46, "+z"), fuerza=(0.20, 0, 0.36, "+z")), suena=("motor", 0.32, 8)),
    "bomba_alberca": dict(m=(0.72, 0.26, 0.36), b=dict(suc=(-0.36, 0, 0.19, "-x"), des=(-0.10, 0, 0.36, "+z"), fuerza=(0.24, 0, 0.27, "+z")), suena=("motor", 0.34, 8)),
    "hidroneumatico": dict(m=(0.86, 0.52, 1.20), b=dict(ent=(-0.43, 0.08, 0.20, "-x"), sal=(0.43, 0.08, 0.20, "+x"), fuerza=(-0.22, 0.08, 0.36, "+z")), suena=("motor", 0.25, 6)),
    "tanque_caliente": dict(m=(0.66, 0.66, 1.72), b=dict(fria=(0.33, 0, 0.20, "+x"), sal=(0, 0, 1.72, "+z"), ida=(-0.33, 0, 0.36, "-x"), ret=(-0.33, 0, 1.22, "-x"))),
    "tanque_inercia": dict(m=(1.24, 1.24, 2.30), b=dict(ent=(-0.62, 0, 1.75, "-x"), sal=(-0.62, 0, 0.45, "-x"), ent2=(0.62, 0, 0.45, "+x"), sal2=(0.62, 0, 1.75, "+x"))),
    "cisterna": dict(m=(2.50, 2.50, 2.90), b=dict(ent=(0, 1.25, 2.30, "+y"), sal=(0, 1.25, 0.25, "+y"))),
    "colector_solar": dict(m=(2.10, 1.16, 0.44), b=dict(fria=(-1.05, 0.50, 0.12, "-x"), caliente=(1.05, -0.50, 0.36, "+x"))),
    "inversor": dict(m=(0.50, 0.20, 0.66), b=dict(cc=(-0.13, -0.02, 0, "-z"), ca=(0.13, -0.02, 0, "-z"))),
    "bateria": dict(m=(0.66, 0.20, 1.10), b=dict(cc=(0, -0.02, 1.10, "+z"))),
    "centro_carga": dict(m=(0.42, 0.13, 0.62), b=dict(ent=(0, -0.01, 0, "-z"), sal=(0, -0.01, 0.62, "+z"))),
    "caja_paso": dict(m=(0.30, 0.12, 0.44), b=dict(ent=(0, 0.01, 0, "-z"), **{f"i{k}": (-0.15, 0.01, 0.05 + k * 0.068, "-x") for k in range(6)}, **{f"d{k}": (0.15, 0.01, 0.05 + k * 0.068, "+x") for k in range(6)}), libres=True),
    "antena": dict(m=(0.26, 0.26, 0.34), b=dict(ent=(0, 0, 0, "-z"))),
    "tablero_general": dict(m=(2.40, 0.62, 2.10), b=dict(ent=(-0.90, -0.05, 2.10, "+z"), sal=(0, -0.05, 2.10, "+z"), sal2=(0.90, -0.05, 2.10, "+z"))),
    "transferencia": dict(m=(0.90, 0.45, 1.90), b=dict(ent=(-0.22, 0, 1.90, "+z"), planta=(0.22, 0, 1.90, "+z"), sal=(0, 0, 1.90, "+z"))),
    "transformador": dict(m=(1.85, 1.65, 1.55), b=dict(alta=(-0.40, 0.55, 0, "-z"), baja=(0.40, 0.55, 0, "-z")), suena=("trafo", 0.42, 9)),
    "planta": dict(m=(4.60, 1.60, 2.55), b=dict(fuerza=(2.30, 0, 0.50, "+x"), diesel=(-2.30, 0.35, 0.40, "-x")), suena=None),
    "tanque_diesel": dict(m=(2.20, 1.20, 1.55), b=dict(sal=(1.10, 0, 0.42, "+x"))),
    "rack_baterias": dict(m=(2.40, 0.90, 2.20), b=dict(cc=(0, -0.10, 2.20, "+z")), suena=("trafo", 0.25, 6)),
    "filtro_arena": dict(m=(0.70, 0.78, 1.02), b=dict(ent=(-0.35, 0.10, 0.80, "-x"), sal=(0.35, 0.10, 0.80, "+x"))),
    "clorador": dict(m=(0.34, 0.16, 0.44), b=dict(ent=(-0.17, 0.04, 0.12, "-x"), sal=(0.17, 0.04, 0.12, "+x"))),
    "dosificador": dict(m=(0.72, 0.40, 0.92), b=dict(sal=(0, 0.02, 0.92, "+z"))),
    "intercambiador": dict(m=(0.52, 0.86, 1.15), b=dict(a_ent=(-0.15, 0.43, 0.95, "+y"), a_sal=(-0.15, 0.43, 0.22, "+y"), b_ent=(0.15, 0.43, 0.22, "+y"), b_sal=(0.15, 0.43, 0.95, "+y"))),
    "osmosis": dict(m=(4.20, 1.00, 2.05), b=dict(mar=(-2.10, 0, 0.45, "-x"), sal=(2.10, 0.25, 1.35, "+x"), rechazo=(2.10, -0.25, 0.60, "+x"), fuerza=(-1.20, -0.50, 1.30, "-y")), suena=("bombeo", 0.6, 15)),
    "tanque_medios": dict(m=(1.06, 1.06, 2.25), b=dict(ent=(-0.53, 0, 1.85, "-x"), sal=(0.53, 0, 0.32, "+x"))),
    "reactor": dict(m=(3.40, 1.90, 2.40), b=dict(ent=(-1.70, 0, 1.90, "-x"), sal=(1.70, 0, 0.50, "+x"), aire=(0, -0.95, 2.10, "-y")), suena=("bombeo", 0.3, 10)),
    "soplador": dict(m=(0.95, 0.70, 0.85), b=dict(sal=(0, 0, 0.85, "+z"), fuerza=(0.40, 0.20, 0.30, "+x")), suena=("motor", 0.45, 12)),
    "rack_datos": dict(m=(0.62, 0.80, 2.05), b=dict(ent=(0, -0.20, 2.05, "+z")), suena=("trafo", 0.18, 4)),
    "lavadora": dict(m=(1.10, 1.15, 1.75), b=dict(fria=(-0.25, -0.575, 1.40, "-y"), caliente=(0.05, -0.575, 1.40, "-y"), drenaje=(0.30, -0.575, 0.14, "-y")), suena=("motor", 0.4, 11)),
    "secadora": dict(m=(1.05, 1.20, 1.95), b=dict(aire=(0, -0.60, 1.60, "-y")), suena=("motor", 0.4, 11)),
    "trampa_grasa": dict(m=(1.30, 0.80, 0.55), b=dict(ent=(-0.65, 0, 0.38, "-x"), sal=(0.65, 0, 0.30, "+x"))),
    "gabinete_incendio": dict(m=(0.72, 0.22, 0.86), b=dict(ent=(-0.24, -0.04, 0, "-z"))),
    "difusor": dict(m=(1.20, 0.11, 0.04), b=dict()),
}


def gira(x, y, rz):
    a = math.radians(rz)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def hacia(d, rz):
    """Dirección de una boca («+x», «-z»…) ya girada, como vector."""
    v = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[d[1]]
    s = 1 if d[0] == "+" else -1
    x, y = gira(v[0] * s, v[1] * s, rz)
    return (round(x, 6), round(y, 6), v[2] * s)


class Red:
    """Red de servicios de un edificio, por ZONAS (un patio, un cuarto de máquinas, una azotea): cada zona es un conjunto de objetos.
    `gemelo()` da la misma red reflejada en X (la villa en espejo); quien la dibuja refleja también las máquinas, pero no sus letreros."""

    def __init__(self, modelo):
        self.modelo, self.var = modelo, "A"
        self.maq, self.bocas, self.lineas, self.sueltos, self.zonas, self.puertas, self.ruta = {}, {}, [], [], {}, [], []
        self.zona_ = None
        self.libres, self.naves, self.techos, self.cercos, self.pisos, self.muros, self.campos, self.escalera = [], [], [], [], [], {}, [], None

    # — zonas —
    def zona(self, id_, x, y, z, nombre=""):
        """Abre una zona: lo que se ponga después va en el conjunto `red_<modelo>_<id>`, con origen en (x, y, z)."""
        self.zona_ = id_
        self.zonas[id_] = dict(o=(x, y, z), nombre=nombre or id_)
        return self

    def piso(self, x0, x1, y0, y1, z):
        """Losa o piso donde se apoyan los soportes de los tubos que pasan por encima."""
        self.pisos.append((min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z))
        return self

    def techo(self, x0, x1, y0, y1, z):
        """Losa, pérgola o entrepiso del que se cuelgan los tubos que van más cerca de arriba que del piso."""
        self.techos.append((min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z))
        return self

    def libre(self, x0, x1, y0, y1):
        """Paso de gente: aquí no se planta ninguna pata (el edificio pone una viga que carga los tubos)."""
        self.libres.append((min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1)))
        return self

    def nave(self, x0, x1, y0, y1, z, alto, puerta_x, claros=2, nombre=""):
        """Cuarto de máquinas techado, con el frente hacia +Y y su puerta en `puerta_x`."""
        self.naves.append(dict(x0=min(x0, x1), x1=max(x0, x1), y0=y0, y1=y1, z=z, alto=alto, puerta=puerta_x, nombre=nombre))
        self.techo(x0, x1, y0, y1, z + alto)
        self.puerta(puerta_x, y1, z, 0, (puerta_x, y1 - 1.2, z), ancho=1.8, alto=2.5, que="puerta")
        return self

    def muro(self, dx, dy):
        """Hacia dónde queda el muro de la zona actual: ahí se agarran las abrazaderas de lo que sube."""
        self.muros[self.zona_] = (dx, dy)
        return self

    def pon(self, id_, tipo, x, y, z, rz=0, muro=False, **extra):
        """Máquina `tipo` (de MAQ) con nombre propio: sus bocas quedan disponibles como «nombre.boca»."""
        if id_ in self.maq:
            raise KeyError(f"{self.modelo}: máquina repetida «{id_}»")
        q = MAQ[tipo]
        self.maq[id_] = dict(tipo=tipo, x=x, y=y, z=z, rz=rz, zona=self.zona_, muro=muro, **extra)
        for n, (bx, by, bz, d) in q["b"].items():
            gx, gy = gira(bx, by, rz)
            self.bocas[f"{id_}.{n}"] = dict(p=(x + gx, y + gy, z + bz), d=hacia(d, rz), maq=id_)
        return self

    def boca(self, id_, x, y, z, d="-z", que="pase"):
        """Punto donde la red entra a la obra: un pase de losa o de muro, un registro en el piso, una coladera. `que` dice qué hay ahí."""
        v = hacia(d, 0)
        self.bocas[id_] = dict(p=(x, y, z), d=v, que=que, zona=self.zona_)
        return self

    def suelto(self, objeto, x, y, z, rz=0, s=1.0):
        """Objeto del catálogo que no es máquina: extintor, bitácora, herramienta, letrero."""
        self.sueltos.append(dict(que=objeto, x=x, y=y, z=z, rz=rz, s=s, zona=self.zona_))
        return self

    def puerta(self, x, y, z, rz, dentro, ancho=0.9, alto=2.05, que="celosía", id_=""):
        self.suelto("maq_puerta_nave" if que == "puerta" else "maq_puerta_patio", x, y, z, rz)
        self.puertas.append(dict(x=x, y=y, z=z, rz=rz, ancho=ancho, alto=alto, dentro=tuple(dentro), que=que, id=id_ or f"p{len(self.puertas)}"))
        return self

    def camino(self, *pts):
        """Ruta de servicio a pie, punto por punto (x, y, z), desde afuera hasta la máquina."""
        self.ruta.append(list(pts))
        return self

    def te(self, id_, de, a, x=None, y=None, z=None):
        """Derivación: un punto SOBRE la línea que va de `de` a `a`, donde arranca otra. Se da lo que se sepa de su lugar (x, y o z)."""
        L = next(l for l in self.lineas if l["de"] == de and l["a"] == a)
        q = (x, y, z)
        for p0, p1 in zip(L["pts"], L["pts"][1:]):
            u = [p1[i] - p0[i] for i in range(3)]
            for i in range(3):
                if q[i] is None or abs(u[i]) < 1e-6:
                    continue
                t = (q[i] - p0[i]) / u[i]
                p = tuple(p0[k] + u[k] * t for k in range(3))
                if 0 <= t <= 1 and all(q[k] is None or abs(p[k] - q[k]) < 0.003 for k in range(3)):
                    self.bocas[id_] = dict(p=p, d=(0, 0, 0), que="te", zona=self.zona_, eje=i, tipo=L["tipo"])
                    return self
        raise ValueError(f"{self.modelo}: la derivación «{id_}» no cae sobre la línea {de}→{a}")

    def mete(self, modulo, x, y, z, rz=0, pref=""):
        """Copia un módulo (otra Red, en su propio marco) girado y puesto en su lugar, con `pref` delante de cada nombre."""
        def m(p, suma=True):
            gx, gy = gira(p[0], p[1], rz)
            return (x + gx, y + gy, z + p[2]) if suma else (round(gx, 6), round(gy, 6), p[2])
        n = lambda k: f"{pref}{k}"
        zn = (lambda q: q["zona"]) if modulo.zonas else (lambda q: self.zona_)        # si el módulo trae sus zonas, se respetan
        for k, zz in modulo.zonas.items():
            self.zonas[k] = dict(zz, o=m(zz["o"]))
        for k, q in modulo.maq.items():
            a = m((q["x"], q["y"], q["z"]))
            self.maq[n(k)] = dict(q, x=a[0], y=a[1], z=a[2], rz=q["rz"] + rz, zona=zn(q))
        for k, b in modulo.bocas.items():
            self.bocas[n(k)] = dict(b, p=m(b["p"]), d=m(b["d"], False), **(dict(maq=n(b["maq"])) if "maq" in b else dict(zona=zn(b))))
        for l in modulo.lineas:
            self.lineas.append(dict(l, de=n(l["de"]), a=n(l["a"]), pts=[m(p) for p in l["pts"]], zona=zn(l)))
        for q in modulo.sueltos:
            a = m((q["x"], q["y"], q["z"])); self.sueltos.append(dict(q, x=a[0], y=a[1], z=a[2], rz=q["rz"] + rz, zona=zn(q)))
        for p in modulo.puertas:
            a = m((p["x"], p["y"], p["z"])); self.puertas.append(dict(p, x=a[0], y=a[1], z=a[2], rz=p["rz"] + rz, dentro=m(p["dentro"]), id=n(p["id"])))
        self.cercos += [dict(c, x=m((c["x"], c["y"], c["z"]))[0], y=m((c["x"], c["y"], c["z"]))[1], z=z + c["z"], rz=c["rz"] + rz) for c in modulo.cercos]
        self.ruta += [[m(p) for p in t] for t in modulo.ruta]
        if rz % 180 == 0:
            for a, b, c, d, zz in modulo.pisos:
                (ax, ay, az), (bx, by, _) = m((a, c, zz)), m((b, d, zz))
                self.piso(ax, bx, ay, by, az)
            for a, b, c, d, zz in modulo.techos:
                (ax, ay, az), (bx, by, _) = m((a, c, zz)), m((b, d, zz))
                self.techo(ax, bx, ay, by, az)
            for a, b, c, d in modulo.libres:
                (ax, ay, _), (bx, by, _) = m((a, c, 0)), m((b, d, 0))
                self.libre(ax, bx, ay, by)
            self.naves += [dict(q, x0=q["x0"] + x, x1=q["x1"] + x, y0=q["y0"] + y, y1=q["y1"] + y, z=q["z"] + z, puerta=q["puerta"] + x) for q in modulo.naves] if rz == 0 else []
        return self

    def cerco(self, x, y, z, w, d, alto=1.8, rz=0, puerta="frente", px=0.0):
        """Patio cercado con celosía de teca, abierto al cielo: centro (x, y), ancho w, fondo d; `puerta` en «frente», «der» o «izq», corrida px."""
        self.cercos.append(dict(x=x, y=y, z=z, w=w, d=d, alto=alto, rz=rz, puerta=puerta, px=px))
        lado = {"frente": (px, d / 2, 0), "der": (w / 2, px, -90), "izq": (-w / 2, px, 90)}[puerta]
        alto = max(alto, 2.10)
        self.cercos[-1]["alto"] = alto
        gx, gy = gira(lado[0], lado[1], rz)
        ix, iy = gira(*{"frente": (px, d / 2 - 0.55), "der": (w / 2 - 0.55, px), "izq": (-w / 2 + 0.55, px)}[puerta], rz)
        self.puerta(x + gx, y + gy, z, rz + lado[2], (x + ix, y + iy, z), alto=2.05)
        return self

    # — líneas —
    def linea(self, tipo, de, a, via=(), fin="xyz", ini=None, valvulas=(), d=None, sale=0.10, entra=None, letra=True, w=None, h=None, bajo=False, muro=None):
        """Tubo de la boca `de` a la boca `a`. Sale derecho `sale` metros de cada una; `via` = puntos intermedios, con None en la coordenada
        que no cambia; entre punto y punto sigue los ejes en el orden `fin`. Los soportes bajan
        solos al `piso` que haya debajo; lo que sube se agarra a su `muro`. `bajo` = va enterrado: cuenta en la red, no se dibuja. `valvulas` = [(objeto, fracción del largo), …]."""
        A, B = self.bocas[de], self.bocas[a]
        p0, p1 = A["p"], B["p"]
        q0 = tuple(p0[i] + A["d"][i] * sale for i in range(3))
        entra = sale if entra is None else entra
        q1 = tuple(p1[i] + B["d"][i] * entra for i in range(3)) if not B.get("que") else tuple(p1[i] - B["d"][i] * entra for i in range(3))
        if A.get("que"):
            q0 = tuple(p0[i] - A["d"][i] * sale for i in range(3))
        pts = [p0, q0]

        def ve(q, orden):
            for eje in orden:
                k = "xyz".index(eje)
                if abs(q[k] - pts[-1][k]) > 1e-4:
                    n = list(pts[-1]); n[k] = q[k]; pts.append(tuple(n))
        for v in via:
            ve([pts[-1][i] if v[i] is None else v[i] for i in range(3)], ini or fin)
        ve(q1, fin)
        pts.append(p1)
        lim = [pts[0]]
        for p in pts[1:]:                                             # sin puntos repetidos ni en línea recta
            if math.dist(p, lim[-1]) < 1e-4:
                continue
            if len(lim) > 1:
                u = [lim[-1][i] - lim[-2][i] for i in range(3)]; w_ = [p[i] - lim[-1][i] for i in range(3)]
                nu, nw = math.hypot(*u), math.hypot(*w_)
                if sum(u[i] * w_[i] for i in range(3)) > 0.99999 * nu * nw:
                    lim.pop()
            lim.append(p)
        self.lineas.append(dict(tipo=tipo, de=de, a=a, pts=[tuple(round(c, 4) for c in p) for p in lim], zona=self.zona_, valvulas=list(valvulas), d=d, letra=letra, w=w, h=h, bajo=bajo, muro=muro or self.muros.get(self.zona_)))
        return self

    def gemelo(self, modelo):
        """La misma red reflejada en X, para el edificio en espejo."""
        G, m = Red(modelo), lambda t: (-t[0], t[1], t[2])
        G.var = "B"
        G.zonas = {k: dict(z, o=m(z["o"])) for k, z in self.zonas.items()}
        G.maq = {k: dict(q, x=-q["x"], rz=-q["rz"]) for k, q in self.maq.items()}
        G.bocas = {k: dict(b, p=m(b["p"]), d=m(b["d"])) for k, b in self.bocas.items()}
        G.lineas = [dict(l, pts=[m(p) for p in l["pts"]], muro=l["muro"] and (-l["muro"][0], l["muro"][1])) for l in self.lineas]
        G.pisos = [(-b, -a, c, d, z) for a, b, c, d, z in self.pisos]
        G.techos = [(-b, -a, c, d, z) for a, b, c, d, z in self.techos]
        G.campos = [dict(c, x=-c["x"]) for c in self.campos]
        G.escalera = self.escalera and dict(self.escalera, x=-self.escalera["x"], rz=-self.escalera["rz"])
        G.sueltos = [dict(q, x=-q["x"], rz=-q["rz"]) for q in self.sueltos]
        G.puertas = [dict(p, x=-p["x"], rz=-p["rz"], dentro=m(p["dentro"])) for p in self.puertas]
        G.cercos = [dict(c, x=-c["x"], rz=-c["rz"], px=-c["px"], puerta={"der": "izq", "izq": "der"}.get(c["puerta"], c["puerta"])) for c in self.cercos]
        G.ruta = [[m(p) for p in r] for r in self.ruta]
        return G

    # — revisión —
    def revisa(self):
        """Lista de problemas (vacía = todo bien): puntas sueltas, bocas sin línea, tubos que se regresan."""
        mal, usadas = [], set()
        for L in self.lineas:
            for k, i in (("de", 0), ("a", -1)):
                usadas.add(L[k])
                if math.dist(L["pts"][i], self.bocas[L[k]]["p"]) > 0.002:
                    mal.append(f"{self.modelo}: {L['tipo']} {L['de']}→{L['a']}: la punta «{k}» no llega a su boca")
            for p, q, r in zip(L["pts"], L["pts"][1:], L["pts"][2:]):
                u, v = [q[i] - p[i] for i in range(3)], [r[i] - q[i] for i in range(3)]
                if sum(a * b for a, b in zip(u, v)) < -1e-6:
                    mal.append(f"{self.modelo}: {L['tipo']} {L['de']}→{L['a']}: se regresa sobre sí misma en {q}")
        for b, d in self.bocas.items():
            if d.get("que") == "te":
                continue
            if b not in usadas and not MAQ.get(self.maq.get(d.get("maq"), {}).get("tipo"), {}).get("libres"):
                mal.append(f"{self.modelo}: la boca «{b}» quedó sin línea")
        for r in self.ruta:                                                          # nadie pasa por encima de un panel
            for p, q in zip(r, r[1:]):
                for c in self.campos:
                    if abs(c["z"] - p[2]) > 1.2: continue
                    w, d = c["nx"] * 0.58 + 0.25, (c["ny"] - 1) / 2 * c["paso"] + 1.15
                    if any(abs(p[0] + (q[0] - p[0]) * t / 20 - c["x"]) < w and abs(p[1] + (q[1] - p[1]) * t / 20 - c["y"]) < d for t in range(21)):
                        mal.append(f"{self.modelo}: el andador {p}→{q} pisa los paneles"); break
        return mal

    def atraviesa(self, medidas):
        """Avisa si algo parado en una nave se mete en un muro, choca con la puerta o quedó en la calle. `medidas` = {objeto: (ancho, fondo, alto)} en metros."""
        mal, cosas = [], [(k, MAQ[m["tipo"]]["m"], m) for k, m in self.maq.items()] + [(q["que"], medidas[q["que"]], q) for q in self.sueltos if q["que"] in medidas and "puerta" not in q["que"] and not any(c in q["que"] for c in ("letrero", "extintor"))]
        for n in self.naves:
            for que, m, q in cosas:
                a = math.radians(q["rz"]); w = (abs(m[0] * math.cos(a)) + abs(m[1] * math.sin(a))) / 2; d = (abs(m[0] * math.sin(a)) + abs(m[1] * math.cos(a))) / 2
                if q["z"] > n["z"] + n["alto"] or q["y"] > n["y1"] + 0.5: continue
                toca = q["x"] + w > n["x0"] and q["x"] - w < n["x1"] and q["y"] + d > n["y0"] and q["y"] - d < n["y1"]
                dentro = q["x"] - w > n["x0"] - 0.08 and q["x"] + w < n["x1"] + 0.08 and q["y"] - d > n["y0"] - 0.40 and q["y"] + d < n["y1"] + 0.08
                if toca and not dentro: mal.append(f"{self.modelo}: {que} atraviesa un muro de «{n['nombre']}» en ({q['x']:.2f}, {q['y']:.2f})")
                if toca and q["z"] < n["z"] + 0.1 and abs(q["x"] - n["puerta"]) < w + 0.75 and q["y"] + d > n["y1"] - 1.2 and m[2] > 0.1: mal.append(f"{self.modelo}: {que} estorba la puerta de «{n['nombre']}»")
        return mal

    def datos(self):
        r3 = lambda t: [round(float(c), 3) for c in t]
        return dict(
            **(dict(var="B") if self.var == "B" else {}), zonas={k: dict(o=r3(z["o"]), nombre=z["nombre"]) for k, z in self.zonas.items()},
            maquinas=[dict(id=k, tipo=m["tipo"], p=r3((m["x"], m["y"], m["z"])), rz=round(m["rz"], 1), zona=m["zona"], muro=m["muro"]) for k, m in self.maq.items()],
            bocas={k: r3(b["p"]) + ([b["que"]] if b.get("que") else []) for k, b in self.bocas.items()},
            lineas=[dict(tipo=l["tipo"], de=l["de"], a=l["a"], **(dict(bajo=1) if l["bajo"] else {}), pts=[r3(p) for p in l["pts"]]) for l in self.lineas],
            puertas=[dict(id=p["id"], p=r3((p["x"], p["y"], p["z"])), rz=p["rz"], ancho=p["ancho"], dentro=r3(p["dentro"]), que=p["que"]) for p in self.puertas],
            rutas=[[r3(p) for p in r] for r in self.ruta], pisos=[r3(p[:5]) for p in self.pisos])


REDES = {}


def red(modelo, espejo=None):
    """Registra la función que arma la red de un modelo. Con `espejo` se declara además su gemelo reflejado."""
    def deco(f):
        def arma():
            if modelo not in _hechas:
                _hechas[modelo] = R = Red(modelo)
                f(R)
            return _hechas[modelo]
        REDES[modelo] = arma
        if espejo:
            REDES[espejo] = lambda: _hechas.setdefault(espejo, arma().gemelo(espejo))
        return f
    return deco


_hechas = {}


def todas():
    import servicios_redes  # noqa: F401  (ahí está la red de cada edificio)
    return {k: f() for k, f in servicios_redes.REDES.items()}


def main():
    redes, mal = todas(), []
    for r in redes.values():
        mal += r.revisa()
    cat = RAIZ / "web/mundo/datos/catalogo.json"
    if cat.exists():
        medidas = {o["id"]: [c / 100 for c in o["medidas"]] for o in json.loads(cat.read_text())["objetos"]}
        for r in redes.values(): mal += r.atraviesa(medidas)
    for m in mal:
        print("⚠ " + m)
    txt = json.dumps({k: r.datos() for k, r in redes.items()}, ensure_ascii=False, separators=(",", ":"))
    SAL.write_text(txt.replace('},"', '},\n"').replace('},{"', '},\n{"') + "\n")
    print(f"✓ {SAL.relative_to(RAIZ)}: {len(redes)} redes, {sum(len(r.maq) for r in redes.values())} máquinas, {sum(len(r.lineas) for r in redes.values())} líneas, {SAL.stat().st_size / 1024:.0f} KB")
    return 1 if mal else 0


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import servicios
    sys.exit(servicios.main())
