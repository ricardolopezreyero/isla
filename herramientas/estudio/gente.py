# RLR · Isla La Encantada — Ricardo López Reyero
# Fábrica de gente: arma la biblioteca de huéspedes y personal del resort como GLB con
# esqueleto y ciclos de caminata, listos para three.js (web/mundo/modelos/gente/).
#
# CÓMO SE CORRE (Blender como módulo de Python, sin interfaz):
#   /tmp/claude-0/s/014417598179/scratchpad/bl/bin/python herramientas/estudio/gente.py
#       → descarga lo que falte, construye todos los GLB, gente.json, CREDITOS.md,
#         las dos hojas de verificación (<borrador>/gente_hoja.png y gente_ciclo.png) y
#         valida cada GLB reimportándolo en una escena limpia (clips, huesos, pesos,
#         cierre del ciclo y que los pies no patinen). Tarda ~2 min en 4 núcleos.
#   Opciones:
#     --solo p01,p07     construye solo esas personas (no reescribe gente.json completo)
#     --sin-hojas        no renderiza las hojas de contacto (Cycles en CPU tarda ~1 min)
#     --sin-descarga     no toca la red (usa lo ya bajado en gente_src/)
#     --depura           pinta las prendas con colores chillones para revisar la segmentación
#                        (escribe en <borrador>/gente_tmp/depura, no pisa los GLB buenos)
#   La carpeta de trabajo se puede mover con la variable de entorno GENTE_BORRADOR
#   (por omisión /tmp/claude-0/s/014417598179/scratchpad). Nada de lo descargado entra al repo.
#
# DE DÓNDE SALE TODO (un solo origen, licencia MIT):
#   Microsoft Rocketbox Avatar Library — https://github.com/microsoft/Microsoft-Rocketbox
#   Copyright (c) 2020 Microsoft. Licencia MIT (LICENSE.md del repositorio).
#   · Mallas, esqueletos y texturas: Assets/Avatars/{Adults,Professions}/<avatar>/
#   · Caminata y reposo (captura de movimiento): Assets/Animations/
#       all_animations_max_motextr_xy/{f,m}_walk_neutral.max.fbx
#       all_animations_max_motextr_static/{f,m}_idle_breathe_01.max.fbx
#   Se baja con git (clon parcial sin blobs + checkout de las rutas necesarias) a
#   <borrador>/gente_src/rocketbox. La licencia MIT pide conservar el aviso de copyright:
#   va en web/mundo/modelos/gente/CREDITOS.md, que este script escribe.
#
# QUÉ HACE CON CADA AVATAR:
#   1. Importa el FBX, lo deja en metros, de pie en el origen y mirando a −Y (= +Z en glTF).
#   2. Separa la ropa de la piel: clasifica las caras del cuerpo por isla UV, color de la
#      textura y hueso dominante, y crea materiales con nombre claro (camisa, pantalon,
#      falda, vestido). En la textura esas zonas se pasan a gris claro para que el color
#      lo ponga el material (baseColorFactor): la web puede reteñir la ropa a su gusto.
#      Las tarjetas de pelo de Rocketbox traen cada triángulo duplicado (una copia por
#      cara); se deja una sola, mirando hacia fuera, y «pelo» sale con alfa recortada y
#      doble cara. Las botas y calcetas se quedan con el calzado (no se tiñen).
#   3. Reduce el esqueleto de 80 a 22 huesos (la cara se funde en «cabeza» y los dedos, ya
#      curvados en pose relajada, en «mano_i/mano_d»). Todos comparten nombres de hueso y
#      la MISMA pose de reposo (la de PERSONAS[0]; los hombres de Rocketbox difieren hasta
#      12° y se corrigen), así que un clip de una persona sirve para cualquier otra.
#   4. Traslada la captura de movimiento al esqueleto (rotaciones en espacio de mundo),
#      quita el avance (la web mueve al personaje), ajusta el tiempo para que el paso
#      corresponda a VELOCIDAD m/s y apoya los pies en z = 0.
#   5. Exporta GLB (sin Draco) con sus texturas embebidas: color a 1024 px en WebP
#      (EXT_texture_webp), normales y rugosidad a 512 px en JPEG 4:4:4.
#
# EL MOLDE (lo que da el realismo; lo demás lo hace al vuelo web/mundo/js/molde_gente.js):
#   · Relieve y brillo de Rocketbox: de sus mapas «_normal» y «_specular» salen el normalTexture
#     y la rugosidad (canal G de «*_mr») de piel, cara y ropa: arrugas, poros gruesos, pliegues.
#   · Máscara de pelo pintado (canal R de «cabeza_mr»): cabello, cejas, barba y bigote de la
#     textura de la cabeza; la web les da hebras en relieve y brillo en banda.
#   · Atributo por vértice «_ZONA» (piel, globo del ojo, sombra del párpado): córnea brillante,
#     esclerótica sombreada y poro solo donde hay piel.
#   · Uniforme del personal (uniforme=True): parche «bordado» ceñido al pecho izquierdo con el
#     monograma y «ISLA LA ENCANTADA», «placa» metálica del nombre en el derecho (UV 0–1: la web
#     dibuja el nombre) y, en los vestidos, cinturón «vivo». Blusa y falda se funden en una sola
#     prenda «vestido», aclaradas por separado para que queden del mismo tono.
#   · Belleza «de portada» para personas originales (embellece / embellece_cara, tabla BELLEZA):
#     párpados relajados, ojo almendrado, nariz fina, labios con volumen y media sonrisa, quijada
#     y cuello finos (ellas) o mentón definido (ellos), cabeza algo más chica, piernas más largas
#     y cintura; piel pareja y luminosa, maquillaje suave en 4 paletas, cejas con pelitos, barba
#     de tres días (barba3), tela limpia y botas pintadas de piel (sin_botas). La receta completa
#     está en docs/14-habitantes-y-charla.md, sección «Molde».
#   · Anteojos a la medida de cada cara: objeto rígido «lentes» (materiales «armazon» y «cristal»)
#     colgado del hueso «cabeza»; sale oculto (escala 0) salvo en quien los trae de fábrica.
#   · Variantes: «tono» (corrimiento Lab de la tez) y «pelo_color» sacan personas distintas de
#     un mismo avatar; «quita_uv» retira gorras y quepis que vienen dentro de la cabeza.
import json
import math
import os
import struct
import subprocess
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from PIL import Image, ImageDraw, ImageFilter

_RLR = "Ricardo López Reyero"

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SALIDA = os.environ.get("GENTE_SALIDA") or os.path.join(RAIZ, "web", "mundo", "modelos", "gente")
BORRADOR = os.environ.get("GENTE_BORRADOR", "/tmp/claude-0/s/014417598179/scratchpad")
FUENTE = os.path.join(BORRADOR, "gente_src")
TMP = os.path.join(BORRADOR, "gente_tmp")
ROCKETBOX = os.path.join(FUENTE, "rocketbox")
REPO_URL = "https://github.com/microsoft/Microsoft-Rocketbox.git"
REPO_COMMIT = "0943055db6ec570bcef9f2c8b41c9e5467c808f9"  # con el que se verificó

VELOCIDAD = 1.3  # m/s a la que debe avanzar la web al reproducir «caminar» a velocidad 1
FPS = 30
TEX = 1024     # lado de las texturas de color (cuerpo, cabeza, pelo)
TEX_N = 512    # lado de los mapas de relieve (normales) y de rugosidad + máscaras
MARCA = "Isla La Encantada"

# Paleta de resort (sRGB). Los valores por omisión de cada prenda salen de aquí.
PALETA = {
    "blanco": "#f3f0e8", "lino": "#e6dcc8", "arena": "#d2bc98", "marino": "#2b3a55",
    "coral": "#e07a62", "salvia": "#9fb59b", "negro": "#26262b", "celeste": "#a9c6de",
    "terracota": "#c26a4c", "petroleo": "#2f5f6c", "mostaza": "#d6a94a", "rosa": "#e7b7b0",
    "marfil": "#efe9dc", "bronce": "#a8834a", "selva": "#23463a", "oro_viejo": "#b08d57",
}

ANIM = "Assets/Animations/"
CLIPS = {
    "f": {"caminar": ANIM + "all_animations_max_motextr_xy/f_walk_neutral.max.fbx",
          "quieto": ANIM + "all_animations_max_motextr_static/f_idle_breathe_01.max.fbx"},
    "m": {"caminar": ANIM + "all_animations_max_motextr_xy/m_walk_neutral.max.fbx",
          "quieto": ANIM + "all_animations_max_motextr_static/m_idle_breathe_01.max.fbx"},
}

# sup / inf: nombre del material de la prenda de arriba y de la de abajo (iguales = vestido).
# colores: color por omisión de cada prenda (nombre de PALETA o #hex).
# quita: materiales del FBX cuyas caras se eliminan (gorras, etc.).
PERSONAS = [
    dict(id="p01", bella={"quijada": 0.11}, fuente="Adults/Female_Adult_01", sexo="f", rol="huesped",
         nota="rubia, coleta; camisa arremangada y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "blanco", "pantalon": "arena"}),
    dict(id="p02", barba3=True, fuente="Adults/Male_Adult_08", sexo="m", rol="huesped",
         nota="castaño; camisa de lino y pantalón de vestir",
         sup="camisa", inf="pantalon", colores={"camisa": "celeste", "pantalon": "marino"}),
    dict(id="p03", fuente="Adults/Female_Adult_03", sexo="f", rol="huesped",
         nota="pelo negro suelto; blusa de tirantes y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "coral", "pantalon": "lino"}),
    dict(id="p04", fuente="Adults/Male_Adult_01", sexo="m", rol="huesped",
         nota="pelo oscuro ondulado; polo de rayas y bermudas",
         sup="camisa", inf="pantalon", colores={"camisa": "blanco", "pantalon": "arena"}),
    dict(id="p05", fuente="Adults/Female_Party_02", sexo="f", rol="huesped",
         nota="morena, pelo afro; blusa estampada y falda corta",
         sup="camisa", inf="falda", colores={"camisa": "mostaza", "falda": "blanco"}),
    dict(id="p06", tela_lisa=True, tela_limpia=0.85, fuente="Adults/Male_Adult_12", sexo="m", rol="huesped",
         nota="piel oscura, pelo corto; sobrecamisa de mezclilla y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "celeste", "pantalon": "arena"}),
    dict(id="p07", sin_botas=True, fuente="Adults/Female_Party_01", sexo="f", rol="huesped",
         nota="morena, melena ondulada castaña; blusa de tirantes y short",
         sup="camisa", inf="pantalon", colores={"camisa": "coral", "pantalon": "blanco"},
         pelo_color="#4a2f1e", tono=(-10.0, 1.0, 5.0)),
    dict(id="p08", barba3=True, fuente="Adults/Male_Adult_09", sexo="m", rol="huesped",
         nota="rasgos asiáticos; camiseta y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "marino", "pantalon": "lino"}),
    dict(id="p09", fuente="Adults/Female_Adult_17", sexo="f", rol="huesped",
         nota="rubia, moño; camiseta y pantalón, sandalias",
         sup="camisa", inf="pantalon", colores={"camisa": "salvia", "pantalon": "blanco"}),
    dict(id="p10", fuente="Adults/Male_Adult_01", sexo="m", rol="huesped", barba3=True,
         nota="moreno, pelo negro ondulado; polo y bermudas",
         sup="camisa", inf="pantalon", colores={"camisa": "terracota", "pantalon": "arena"},
         pelo_color="#17110e", tono=(-12.0, 1.0, 6.0)),
    dict(id="p11", sin_botas=True, fuente="Adults/Female_Adult_15", sexo="f", rol="huesped",
         nota="castaña, pelo largo suelto; blusa de manga larga y falda a la rodilla",
         sup="camisa", inf="falda", colores={"camisa": "blanco", "falda": "marino"}),
    dict(id="p12", tono=(-3.0, 1.0, 3.0), fuente="Adults/Male_Adult_16", sexo="m", rol="huesped",
         nota="rubio, pelo corto; camiseta y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "petroleo", "pantalon": "arena"}),
    # ── personal: ellas de vestido, ellos de camisa y pantalón; todos con bordado y placa ──
    dict(id="p13", liso=0.55, fuente="Professions/Business_Female_03", sexo="f", rol="staff", uniforme=True,
         nota="pelo negro corto; vestido sastre de manga larga, a la rodilla",
         sup="vestido", inf="vestido", colores={"vestido": "marfil", "vivo": "bronce"}, tol_piel=(10.0, 24.0)),
    dict(id="p14", barba3=True, fuente="Professions/Business_Male_06", sexo="m", rol="staff", uniforme=True,
         nota="castaño oscuro; camisa de manga larga y pantalón de vestir",
         sup="camisa", inf="pantalon", colores={"camisa": "marfil", "pantalon": "marino", "vivo": "bronce"}),
    # ── más huéspedes ──
    dict(id="p15", fuente="Adults/Female_Adult_03", sexo="f", rol="huesped",
         nota="tez clara, pelo negro suelto; blusa de tirantes y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "blanco", "pantalon": "arena"}, tono=(5.0, 0.0, -2.0)),
    dict(id="p16", fuente="Adults/Male_Adult_08", sexo="m", rol="huesped", barba3=True,
         nota="moreno, pelo negro; camisa de lino arremangada y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "blanco", "pantalon": "arena"},
         pelo_color="#15100d", tono=(-14.0, 1.0, 6.0)),
    dict(id="p17", fuente="Adults/Female_Adult_08", sexo="f", rol="huesped",
         nota="castaña, pelo largo; camiseta y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "blanco", "pantalon": "celeste"}),
    dict(id="p18", fuente="Adults/Male_Adult_06", sexo="m", rol="huesped",
         nota="castaño rizado; playera de manga larga y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "terracota", "pantalon": "lino"}),
    dict(id="p19", fuente="Adults/Female_Adult_13", sexo="f", rol="huesped", lentes="sol",
         nota="rubia, pelo corto; blusa sin mangas y pantalón; lentes de sol",
         sup="camisa", inf="pantalon", colores={"camisa": "salvia", "pantalon": "blanco"}),
    dict(id="p20", fuente="Adults/Male_Adult_16", sexo="m", rol="huesped", lentes="vista", barba3=0.5,
         nota="rubio, pelo corto; camiseta y pantalón; anteojos",
         sup="camisa", inf="pantalon", colores={"camisa": "lino", "pantalon": "marino"}, tono=(-5.0, 0.0, 3.0)),
    dict(id="p21", sin_botas=True, fuente="Adults/Female_Adult_15", sexo="f", rol="huesped", lentes="vista",
         nota="pelo castaño claro largo; blusa y falda a la rodilla; anteojos",
         sup="camisa", inf="falda", colores={"camisa": "blanco", "falda": "terracota"},
         pelo_color="#6b4526", tono=(4.0, 0.0, -1.0)),
    dict(id="p22", fuente="Professions/Sports_Male_04", sexo="m", rol="huesped",
         nota="atlético; camiseta sin mangas y short",
         sup="camisa", inf="pantalon", colores={"camisa": "blanco", "pantalon": "marino"}),
    dict(id="p23", sin_botas=True, fuente="Adults/Female_Party_01", sexo="f", rol="huesped",
         nota="rubia, melena ondulada; blusa de tirantes y short",
         sup="camisa", inf="pantalon", colores={"camisa": "blanco", "pantalon": "celeste"}),
    dict(id="p24", tela_lisa=True, tela_limpia=0.85, fuente="Adults/Male_Adult_12", sexo="m", rol="huesped", lentes="sol", barba3=0.7,
         nota="piel morena oscura, pelo corto; sobrecamisa de mezclilla y pantalón; lentes de sol",
         sup="camisa", inf="pantalon", colores={"camisa": "marino", "pantalon": "lino"}, tono=(7.0, 0.0, 0.0)),
    dict(id="p25", fuente="Professions/Sports_Female_02", sexo="f", rol="huesped",
         nota="pelo negro corto; blusa de tirantes y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "coral", "pantalon": "blanco"}),
    dict(id="p26", fuente="Adults/Male_Adult_06", sexo="m", rol="huesped", barba3=True,
         nota="moreno, pelo negro rizado; playera de manga larga y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "salvia", "pantalon": "lino"},
         pelo_color="#17110e", tono=(-13.0, 1.0, 6.0)),
    # ── más personal ──
    dict(id="p27", sin_botas=True, fuente="Adults/Female_Adult_15", sexo="f", rol="staff", uniforme=True,
         nota="tez clara, pelo castaño largo; vestido camisero a la rodilla",
         sup="vestido", inf="vestido", colores={"vestido": "marfil", "vivo": "bronce"},
         pelo_color="#5a3a24", tono=(4.0, 0.0, -2.0)),
    dict(id="p28", fuente="Professions/Pilot_Male_03", sexo="m", rol="staff", uniforme=True, liso=0.6, barba3=0.8,
         nota="pelo oscuro corto; camisa de manga corta y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "marfil", "pantalon": "marino", "vivo": "bronce"},
         quita_uv=[(0.12, 0.575, 1.0, 0.855), (0.32, 0.855, 1.0, 1.0)]),
    dict(id="p29", sin_botas=True, fuente="Adults/Female_Adult_15", sexo="f", rol="staff", uniforme=True,
         nota="pelo castaño oscuro largo; vestido camisero a la rodilla",
         sup="vestido", inf="vestido", colores={"vestido": "marfil", "vivo": "bronce"},
         pelo_color="#2a1c14", tono=(-5.0, 1.0, 4.0)),
    dict(id="p30", fuente="Professions/Police_Male_05", sexo="m", rol="staff", uniforme=True,
         nota="rasgos asiáticos, pelo negro; camisa de manga corta y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "marfil", "pantalon": "marino", "vivo": "bronce"},
         quita_uv=[(0.12, 0.575, 1.0, 0.855), (0.32, 0.855, 1.0, 1.0)]),
    dict(id="p31", fuente="Adults/Female_Adult_11", sexo="f", rol="staff", uniforme=True, sin_botas=True,
         nota="pelo castaño; vestido de punto fino a la rodilla", tela={"vestido": "punto"},
         sup="vestido", inf="vestido", colores={"vestido": "marfil", "vivo": "bronce"}),
    dict(id="p32", fuente="Professions/Business_Male_06", sexo="m", rol="staff", uniforme=True, barba3=True,
         nota="moreno, pelo negro; camisa de manga larga y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "marfil", "pantalon": "marino", "vivo": "bronce"},
         pelo_color="#14100d", tono=(-13.0, 1.0, 6.0)),
    dict(id="p33", fuente="Adults/Female_Adult_11", sexo="f", rol="staff", uniforme=True, sin_botas=True,
         nota="morena, pelo negro; vestido de punto fino a la rodilla", tela={"vestido": "punto"},
         sup="vestido", inf="vestido", colores={"vestido": "marfil", "vivo": "bronce"},
         pelo_color="#18120f", tono=(-11.0, 1.0, 5.0)),
    dict(id="p34", barba3=True, fuente="Adults/Male_Adult_08", sexo="m", rol="staff", uniforme=True,
         nota="moreno claro, pelo negro; camisa de lino arremangada y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "marfil", "pantalon": "marino", "vivo": "bronce"},
         pelo_color="#1c1512", tono=(-9.0, 0.0, 5.0)),
    dict(id="p35", liso=0.55, fuente="Professions/Business_Female_03", sexo="f", rol="staff", uniforme=True,
         nota="morena, pelo castaño corto; vestido sastre",
         sup="vestido", inf="vestido", colores={"vestido": "marfil", "vivo": "bronce"},
         pelo_color="#4a3020", tono=(-8.0, 0.0, 5.0), tol_piel=(10.0, 24.0)),
    dict(id="p36", fuente="Professions/Pilot_Male_03", sexo="m", rol="staff", uniforme=True, liso=0.6,
         nota="moreno, pelo negro corto; camisa de manga corta y pantalón",
         sup="camisa", inf="pantalon", colores={"camisa": "marfil", "pantalon": "marino", "vivo": "bronce"},
         tono=(-13.0, 1.0, 6.0), quita_uv=[(0.12, 0.575, 1.0, 0.855), (0.32, 0.855, 1.0, 1.0)]),
]

# Esqueleto común: hueso de Rocketbox (3ds Max Biped) → nombre en el GLB.
HUESOS = {"Bip01 Pelvis": "pelvis", "Bip01 Spine": "columna", "Bip01 Spine1": "columna1",
          "Bip01 Spine2": "columna2", "Bip01 Neck": "cuello", "Bip01 Head": "cabeza"}
for _l, _s in (("L", "i"), ("R", "d")):
    for _a, _b in (("Clavicle", "clavicula"), ("UpperArm", "brazo"), ("Forearm", "antebrazo"),
                   ("Hand", "mano"), ("Thigh", "muslo"), ("Calf", "pierna"), ("Foot", "pie"),
                   ("Toe0", "punta")):
        HUESOS["Bip01 %s %s" % (_l, _a)] = "%s_%s" % (_b, _s)


def hexa_lineal(h):
    """#rrggbb sRGB → (r, g, b) lineal."""
    h = PALETA.get(h, h).lstrip("#")
    c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return [float(x) for x in lin]


def hexa(h):
    return PALETA.get(h, h)


# ───────────────────────────────── descarga ─────────────────────────────────

def _git(*a, cwd=None):
    return subprocess.run(["git", "-c", "gc.auto=0", *a], cwd=cwd, check=True,
                          capture_output=True, text=True).stdout


def descarga(personas):
    """Clon parcial de Rocketbox y checkout solo de los archivos necesarios."""
    os.makedirs(FUENTE, exist_ok=True)
    if not os.path.isdir(os.path.join(ROCKETBOX, ".git")):
        print("· clonando (sin blobs)", REPO_URL)
        _git("clone", "--depth", "1", "--filter=blob:none", "--no-checkout", REPO_URL, ROCKETBOX)
    arbol = _git("ls-tree", "-r", "--name-only", "HEAD", cwd=ROCKETBOX).splitlines()
    pedir = ["LICENSE.md"]
    for p in personas:
        base = "Assets/Avatars/%s/" % p["fuente"]
        nombre = p["fuente"].split("/")[-1]
        for r in arbol:
            if r == base + "Export/%s.fbx" % nombre or (
                    r.startswith(base + "Textures/") and r.endswith(("_color.tga", "_normal.tga", "_specular.tga"))):
                pedir.append(r)
        for c in CLIPS[p["sexo"]].values():
            pedir.append(c)
    faltan = sorted(set(r for r in pedir if not os.path.exists(os.path.join(ROCKETBOX, r))))
    if faltan:
        print("· bajando %d archivos de Rocketbox…" % len(faltan))
        for i in range(0, len(faltan), 20):
            _git("checkout", "HEAD", "--", *faltan[i:i + 20], cwd=ROCKETBOX)
    return _git("rev-parse", "HEAD", cwd=ROCKETBOX).strip()


# ───────────────────────────────── importación ─────────────────────────────────

def importa_fbx(ruta):
    antes = set(o.name for o in bpy.data.objects)
    bpy.ops.wm.fbx_import(filepath=ruta)
    return [o for o in bpy.data.objects if o.name not in antes]


def importa_avatar(p):
    """Devuelve (armadura, malla) en metros, transformaciones aplicadas, mirando a −Y."""
    nombre = p["fuente"].split("/")[-1]
    nuevos = importa_fbx(os.path.join(ROCKETBOX, "Assets/Avatars", p["fuente"], "Export", nombre + ".fbx"))
    arm = [o for o in nuevos if o.type == "ARMATURE"][0]
    mallas = [o for o in nuevos if o.type == "MESH"]
    for o in nuevos:
        if o.type not in ("ARMATURE", "MESH"):
            bpy.data.objects.remove(o)
    arm.animation_data_clear()
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    bpy.context.view_layer.update()
    # la de más polígonos es el cuerpo completo (hipoly)
    mallas.sort(key=lambda o: -len(o.data.polygons))
    malla = mallas[0]
    for o in mallas[1:]:
        bpy.data.objects.remove(o)
    mw = malla.matrix_world.copy()
    malla.parent = None
    malla.data.transform(mw)
    malla.matrix_world = Matrix()
    aw = arm.matrix_world.copy()
    arm.data.transform(aw)
    arm.matrix_world = Matrix()
    malla.parent = arm
    malla.matrix_parent_inverse = Matrix()
    if malla.data.shape_keys:
        malla.shape_key_clear()
    while malla.data.color_attributes:  # three.js los multiplicaría por la textura
        malla.data.color_attributes.remove(malla.data.color_attributes[0])
    bpy.context.view_layer.update()
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return arm, malla


def triangula(me):
    import bmesh
    if all(p.loop_total == 3 for p in me.polygons):
        return
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()


def endereza_caras(malla):
    """Las tarjetas de pelo de Rocketbox vienen con doble geometría (cada triángulo tiene un
    gemelo coincidente mirando al otro lado) y con caras cuyo giro contradice sus normales:
    con un material de doble cara salen triángulos negros. Reconstruye la malla dejando un
    solo triángulo por tarjeta (el que mira hacia afuera), con el giro acorde a su normal;
    conserva UV, materiales y normales a medida. El material «pelo» va a doble cara."""
    me = malla.data
    nP = len(me.polygons)
    lv = np.zeros(nP * 3, dtype=np.int32)
    me.loops.foreach_get("vertex_index", lv)
    uv = np.zeros(nP * 6, dtype=np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    nombre_uv = me.uv_layers.active.name
    cn = np.zeros(nP * 9, dtype=np.float32)
    me.corner_normals.foreach_get("vector", cn)
    fn = np.zeros(nP * 3, dtype=np.float32)
    me.polygons.foreach_get("normal", fn)
    mi = np.zeros(nP, dtype=np.int32)
    me.polygons.foreach_get("material_index", mi)
    co = np.zeros(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    lv, uv, cn, fn = lv.reshape(nP, 3), uv.reshape(nP, 3, 2), cn.reshape(nP, 3, 3), fn.reshape(nP, 3)
    voltea = (cn.sum(1) * fn).sum(1) < 0
    orden = np.where(voltea[:, None], np.array([0, 2, 1]), np.array([0, 1, 2]))
    lv = np.take_along_axis(lv, orden, 1)
    uv = np.take_along_axis(uv, orden[:, :, None], 1)
    cn = np.take_along_axis(cn, orden[:, :, None], 1)
    # gemelos coincidentes (solo en el material de opacidad): se queda el que mira afuera
    co3 = co.reshape(-1, 3)
    conserva = np.ones(nP, dtype=bool)
    es_pelo = np.array([bool(m) and m.name.endswith("_opacity") for m in me.materials])[mi]
    if es_pelo.any():
        centro = co3[np.unique(lv[es_pelo])].mean(0)
        fn2 = np.cross(co3[lv[:, 1]] - co3[lv[:, 0]], co3[lv[:, 2]] - co3[lv[:, 0]])
        afuera = (fn2 * (co3[lv].mean(1) - centro)).sum(1)
        grupos = {}
        llave = np.round(co3 * 20000).astype(np.int64)
        for f in np.nonzero(es_pelo)[0]:
            k = tuple(sorted(tuple(llave[v]) for v in lv[f]))
            grupos.setdefault(k, []).append(f)
        for fs in grupos.values():
            if len(fs) > 1:
                mejor = max(fs, key=lambda f: afuera[f])
                for f in fs:
                    conserva[f] = f == mejor
    lv, uv, cn, mi = lv[conserva], uv[conserva], cn[conserva], mi[conserva]
    nP = len(lv)
    mats = list(me.materials)
    me.clear_geometry()
    me.from_pydata(co.reshape(-1, 3).tolist(), [], lv.tolist())
    capa = me.uv_layers.new(name=nombre_uv)
    capa.data.foreach_set("uv", uv.ravel())
    me.polygons.foreach_set("material_index", mi)
    me.polygons.foreach_set("use_smooth", np.ones(nP, dtype=bool))
    for m in mats:
        if m.name not in [x.name for x in me.materials if x]:
            me.materials.append(m)
    me.update()
    me.normals_split_custom_set(cn.reshape(-1, 3).tolist())
    me.update()
    return int(voltea.sum()), int((~conserva).sum())


def quita_materiales(malla, claves):
    """Elimina las caras cuyos materiales terminan en alguna de las claves."""
    import bmesh
    me = malla.data
    idx = [i for i, m in enumerate(me.materials) if m and any(m.name.endswith("_" + c) for c in claves)]
    if not idx:
        return
    bm = bmesh.new()
    bm.from_mesh(me)
    caras = [f for f in bm.faces if f.material_index in idx]
    bmesh.ops.delete(bm, geom=caras, context="FACES")
    bm.to_mesh(me)
    bm.free()


def quita_caras_uv(malla, cajas, clave="head"):
    """Quita gorras y quepis que vienen dentro de la malla de la cabeza: elimina las ISLAS de
    caras (piezas sueltas) del material `clave` cuyo centro UV cae, en su mayoría, dentro de
    alguna caja (x0, y0, x1, y1) en coordenadas de imagen (y hacia abajo). La isla más grande
    (la cabeza) nunca se toca."""
    import bmesh
    me = malla.data
    idx = [i for i, m in enumerate(me.materials) if m and m.name.endswith("_" + clave)]
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.active
    caras = [f for f in bm.faces if f.material_index in idx]
    dentro = set(caras)
    vistas, islas = set(), []
    for f0 in caras:
        if f0 in vistas:
            continue
        isla, pila = [], [f0]
        vistas.add(f0)
        while pila:
            f = pila.pop()
            isla.append(f)
            for v in f.verts:
                for g in v.link_faces:
                    if g in dentro and g not in vistas:
                        vistas.add(g)
                        pila.append(g)
        islas.append(isla)
    islas.sort(key=len, reverse=True)
    fuera = []
    for isla in islas[1:]:
        en = 0
        for f in isla:
            u = sum(l[uv].uv.x for l in f.loops) / len(f.loops) % 1.0
            v = 1.0 - sum(l[uv].uv.y for l in f.loops) / len(f.loops) % 1.0
            en += any(c[0] <= u <= c[2] and c[1] <= v <= c[3] for c in cajas)
        if en > 0.6 * len(isla):
            fuera.extend(isla)
    bmesh.ops.delete(bm, geom=fuera, context="FACES")
    bm.to_mesh(me)
    bm.free()
    return len(fuera)


# ───────────────────────────────── belleza: rostro y figura ─────────────────────────────────
# Receta de «portada» para personas ORIGINALES (no imita a nadie): deformación suave de la malla
# guiada por los huesos de la cara de Rocketbox (sus pesos hacen de máscara y sus cabezas, de
# puntos de referencia). Cantidades por sexo, con ±15 % de variación por persona (para que no
# sean clones) y ajustables por ficha con bella={...}; bella=False la apaga.
BELLEZA = {
    #            párpado sup. (°), inf. (°), ojo más grande, canto externo (m), nariz más angosta,
    "f": dict(parpado=13.5, parpado_bajo=4.0, ojo=0.075, canto=0.0010, nariz=0.12, labio=1.0,
              sonrisa=0.0021, quijada=0.075, menton=0.0, pomulo=0.0011, cuello=0.05,
              cabeza=0.045, cintura=0.07, piernas=0.045),
    "m": dict(parpado=10.0, parpado_bajo=3.0, ojo=0.0, canto=0.0, nariz=0.05, labio=0.35,
              sonrisa=0.0016, quijada=-0.012, menton=0.0016, pomulo=0.0010, cuello=0.0,
              cabeza=0.035, cintura=0.03, piernas=0.035),
}


def _sube(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def embellece(p, arm, malla):
    """Retoca la malla ANTES de todo lo demás (insignias, zonas, anteojos y animación se calculan
    ya sobre la persona retocada):
       rostro  párpado superior relajado (tapa 1–2 mm del iris: adiós a la mirada de susto),
               inferior apenas arriba, ojo algo más grande y almendrado (ellas), nariz más
               angosta, labios con volumen y comisuras hacia arriba (media sonrisa), quijada
               y cuello más finos (ellas) o mentón definido (ellos), pómulo marcado;
       figura  cabeza un poco más chica y piernas más largas (≈ 7.8–8 cabezas), cintura definida."""
    if p.get("bella") is False:
        return
    K = dict(BELLEZA[p["sexo"]])
    azar = np.random.RandomState(sum(ord(c) for c in p["id"]) * 7 + 3)
    for k in sorted(K):
        K[k] *= 1.0 + 0.3 * (azar.rand() - 0.5)
    K.update(p.get("bella") or {})
    me = malla.data
    nV = len(me.vertices)
    co = np.zeros(nV * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    W, nombres = pesos(malla, arm)

    def w(n):
        return W[:, nombres.index(n)] if n in nombres else np.zeros(nV)

    def h(n):
        return np.array(arm.data.bones[n].head_local)
    if "Bip01 LEye" in nombres and "Bip01 MNose" in nombres:
        centros = {}
        for s_, sx in (("L", 1.0), ("R", -1.0)):
            vs = w("Bip01 %sEye" % s_) > 0.5
            centros[s_] = co[vs].mean(0) if vs.any() else h("Bip01 %sEye" % s_)
        xm = (centros["L"][0] + centros["R"][0]) / 2
        for s_, sx in (("L", 1.0), ("R", -1.0)):
            c = centros[s_]
            d = co - c
            g = np.exp(-(d ** 2).sum(1) / (2 * 0.017 ** 2))
            co[:, 0] += d[:, 0] * K["ojo"] * g                 # ojo más grande (globo y párpados juntos)
            co[:, 2] += d[:, 2] * K["ojo"] * g
            q = c + np.array([sx * 0.0165, -0.006, 0.0])       # canto externo apenas arriba: almendrado
            co[:, 2] += K["canto"] * np.exp(-((co - q) ** 2).sum(1) / (2 * 0.006 ** 2))
            for nombre, grados in (("EyeBlinkTop", K["parpado"]), ("EyeBlinkBottom", -K["parpado_bajo"])):
                a = np.radians(grados) * w("Bip01 %s%s" % (s_, nombre))    # gira sobre el globo, como al parpadear
                y, z = co[:, 1] - c[1], co[:, 2] - c[2]
                co[:, 1] = c[1] + y * np.cos(a) - z * np.sin(a)
                co[:, 2] = c[2] + y * np.sin(a) + z * np.cos(a)
            q = h("Bip01 %sCheek" % s_)                         # pómulo
            g = np.exp(-((co - q) ** 2).sum(1) / (2 * 0.016 ** 2))
            co[:, 0] += sx * K["pomulo"] * g
            co[:, 1] -= 0.5 * K["pomulo"] * g
            mc = w("Bip01 %sMouthCorner" % s_)                  # comisura: media sonrisa
            co[:, 2] += K["sonrisa"] * mc
            co[:, 0] += sx * 0.0005 * mc
        n0 = h("Bip01 MNose")                                   # nariz: alas y punta más angostas
        d = co - n0
        g = np.exp(-(d[:, 0] ** 2 / (2 * 0.020 ** 2) + d[:, 1] ** 2 / (2 * 0.030 ** 2) + (d[:, 2] + 0.004) ** 2 / (2 * 0.016 ** 2)))
        co[:, 0] = xm + (co[:, 0] - xm) * (1 - K["nariz"] * g)
        lb = w("Bip01 MBottomLip") + w("Bip01 LMouthBottom") + w("Bip01 RMouthBottom")   # labios con volumen
        lu = w("Bip01 MUpperLip")
        co[:, 1] -= (0.0013 * lb + 0.0007 * lu) * K["labio"]
        co[:, 2] += (-0.0003 * lb + 0.0001 * lu) * K["labio"]      # casi nada en vertical: la boca sigue cerrada
        zb, zc = h("Bip01 MBottomLip")[2], h("Bip01 LCheek")[2]
        baja = _sube(zc, zb, co[:, 2]) if zb > zc else 1 - _sube(zb, zc, co[:, 2])       # 0 en el pómulo → 1 en la boca
        cae = _sube(zb - 0.080, zb - 0.036, co[:, 2])                                    # y se apaga hacia el cuello
        lado = 1 - _sube(0.075, 0.115, np.abs(co[:, 0] - xm))
        co[:, 0] = xm + (co[:, 0] - xm) * (1 - K["quijada"] * baja * cae * lado)       # quijada y mejilla baja
        q = np.array([xm, h("Bip01 MBottomLip")[1], zb - 0.030])                         # mentón
        co[:, 1] -= K["menton"] * np.exp(-((co - q) ** 2).sum(1) / (2 * 0.018 ** 2))
        if K["cuello"]:
            eje = h("Bip01 Neck")
            wn = np.clip(w("Bip01 Neck"), 0, 1)
            co[:, 0] = eje[0] + (co[:, 0] - eje[0]) * (1 - K["cuello"] * wn)
            co[:, 1] = eje[1] + (co[:, 1] - eje[1]) * (1 - K["cuello"] * wn)
        # cabeza un poco más chica (todo lo que cuelga de ella: cara, pelo): más «cabezas» de estatura
        fam = [i for i, n in enumerate(nombres) if any(k in n for k in ("Head", "Eye", "Jaw", "Lip", "Mouth", "brow", "Brow", "Cheek", "Nose", "Tongue"))]
        wh = np.clip(W[:, fam].sum(1), 0, 1)
        piv = h("Bip01 Head")
        co[:] = piv + (co - piv) * (1 - K["cabeza"] * wh)[:, None]
    # cintura
    if "Bip01 Pelvis" in nombres:
        zp = h("Bip01 Pelvis")[2]
        brazos = [i for i, n in enumerate(nombres) if any(k in n for k in ("Arm", "Hand", "Finger", "Clavicle"))]
        torso = 1 - np.clip(W[:, brazos].sum(1) * 1.5, 0, 1)
        g = np.exp(-(co[:, 2] - (zp + 0.10)) ** 2 / (2 * 0.065 ** 2)) * torso
        eje = h("Bip01 Pelvis")
        co[:, 0] = eje[0] + (co[:, 0] - eje[0]) * (1 - K["cintura"] * g)
        co[:, 1] = eje[1] + (co[:, 1] - eje[1]) * (1 - K["cintura"] * 0.6 * g)
    # piernas más largas: estira en Z todo lo que queda bajo la cadera (malla y huesos por igual)
    k = 1 + K["piernas"]
    z0 = h("Bip01 L Thigh")[2] - 0.02

    def estira(z):
        return z * k if z < z0 else z + (k - 1) * z0
    co[:, 2] = np.where(co[:, 2] < z0, co[:, 2] * k, co[:, 2] + (k - 1) * z0)
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    for o in bpy.data.objects:
        o.select_set(o is arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for eb in arm.data.edit_bones:
        eb.use_connect = False
    for eb in arm.data.edit_bones:
        eb.head.z, eb.tail.z = estira(eb.head.z), estira(eb.tail.z)
    bpy.ops.object.mode_set(mode="OBJECT")


def pesos(malla, arm):
    """Matriz densa de pesos (vértices × huesos) y lista de nombres de hueso."""
    nombres = [b.name for b in arm.data.bones]
    ind = {n: i for i, n in enumerate(nombres)}
    gi = {g.index: ind[g.name] for g in malla.vertex_groups if g.name in ind}
    W = np.zeros((len(malla.data.vertices), len(nombres)), dtype=np.float64)
    for v in malla.data.vertices:
        for g in v.groups:
            j = gi.get(g.group)
            if j is not None:
                W[v.index, j] += g.weight
    s = W.sum(1)
    if (s == 0).any():  # vértices sin pesos: heredan los del vértice con pesos más cercano
        co = np.array([v.co[:] for v in malla.data.vertices])
        con = np.nonzero(s > 0)[0]
        for v in np.nonzero(s == 0)[0]:
            W[v] = W[con[np.argmin(((co[con] - co[v]) ** 2).sum(1))]]
        s = W.sum(1)
    return W / s[:, None], nombres


# ───────────────────────────────── ropa y texturas ─────────────────────────────────

def _lab(rgb):
    """sRGB 0..1 (…,3) → CIE Lab."""
    c = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ M.T / np.array([0.9505, 1.0, 1.089])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def _zona(nombre):
    n = nombre.replace("Bip01 ", "")
    if "Finger" in n or "Hand" in n:
        return "mano"
    if "UpperArm" in n or "Forearm" in n or "Clavicle" in n:
        return "brazo"
    if n in ("Spine1", "Spine2", "Neck"):
        return "torso"
    if n in ("Pelvis", "Spine"):
        return "cintura"
    if "Thigh" in n or "Calf" in n:
        return "pierna"
    if "Foot" in n or "Toe" in n:
        return "pie"
    return "cabeza"


ZONAS = ["mano", "brazo", "torso", "cintura", "pierna", "pie", "cabeza"]


def textura_de(p, clave, tipo="color"):
    d = os.path.join(ROCKETBOX, "Assets/Avatars", p["fuente"], "Textures")
    for f in sorted(os.listdir(d)):
        if f.endswith("_%s_%s.tga" % (clave, tipo)):
            return os.path.join(d, f)
    return None


def segmenta(p, malla, W, nombres):
    """Clasifica las caras del material «body» en piel/calzado («cuerpo»), prenda de arriba
    y prenda de abajo. Devuelve (clase por cara, datos de la malla)."""
    me = malla.data
    nP = len(me.polygons)
    lv = np.zeros(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", lv)
    tv = lv.reshape(nP, 3)
    uv = np.zeros(len(me.loops) * 2)
    me.uv_layers.active.data.foreach_get("uv", uv)
    tuv = uv.reshape(nP, 3, 2)
    mi = np.zeros(nP, dtype=np.int64)
    me.polygons.foreach_get("material_index", mi)
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    area = np.zeros(nP)
    me.polygons.foreach_get("area", area)
    mats = [m.name.split("_")[-1] if m else "" for m in me.materials]
    es_cuerpo = np.array([mats[i] == "body" for i in mi])
    # zona por cara (reparto de pesos por zona)
    zi = np.array([ZONAS.index(_zona(n)) for n in nombres])
    Wz = np.zeros((W.shape[0], len(ZONAS)))
    for k in range(len(ZONAS)):
        Wz[:, k] = W[:, zi == k].sum(1)
    Fz = Wz[tv].mean(1)  # (caras, zonas)
    # islas UV (solo cuerpo)
    padre = np.arange(nP)

    def raiz(i):
        while padre[i] != i:
            padre[i] = padre[padre[i]]
            i = padre[i]
        return i
    visto = {}
    for f in np.nonzero(es_cuerpo)[0]:
        for k in range(3):
            clave = (int(tv[f, k]), int(round(tuv[f, k, 0] * 4096)), int(round(tuv[f, k, 1] * 4096)))
            g = visto.get(clave)
            if g is None:
                visto[clave] = f
            else:
                a, b = raiz(f), raiz(g)
                if a != b:
                    padre[a] = b
    isla = np.array([raiz(i) for i in range(nP)])
    # color de la textura en 7 puntos por cara
    img = np.asarray(Image.open(textura_de(p, "body")).convert("RGB").resize((TEX, TEX), Image.LANCZOS)) / 255.0
    bar = np.array([[1 / 3, 1 / 3, 1 / 3], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6], [.45, .45, .1], [.45, .1, .45], [.1, .45, .45]])
    puv = np.einsum("sk,fkc->fsc", bar, tuv) % 1.0
    px = np.clip((puv[..., 0] * TEX).astype(int), 0, TEX - 1)
    py = np.clip(((1 - puv[..., 1]) * TEX).astype(int), 0, TEX - 1)
    lab = _lab(img[py, px])  # (caras, 7, 3)
    manos = es_cuerpo & (Fz[:, 0] > 0.8)
    ref = np.median(lab[manos].reshape(-1, 3), 0) if manos.sum() > 10 else np.array([65., 15., 20.])
    dab = np.hypot(lab[..., 1] - ref[1], lab[..., 2] - ref[2])
    dl = np.abs(lab[..., 0] - ref[0])
    tol = p.get("tol_piel", (15.0, 32.0))
    fpiel = ((dab < tol[0]) & (dl < tol[1])).mean(1)
    labm = lab.mean(1)
    clase = np.full(nP, "", dtype=object)
    clase[~es_cuerpo] = "otro"
    piel = np.zeros(nP, dtype=bool)
    zc = co[tv].mean(1)[:, 2]
    z_rodilla = max(co[:, 2][W[:, nombres.index("Bip01 L Calf")] > 0.5].max(), 0.3) - 0.04
    sup_i, inf_i, pie_i, amb = [], [], [], []
    for r in np.unique(isla[es_cuerpo]):
        fs = np.nonzero((isla == r) & es_cuerpo)[0]
        a = area[fs]
        z = (Fz[fs] * a[:, None]).sum(0) / a.sum()
        parte = (fpiel[fs] * a).sum() / a.sum()
        puede = z[0] + z[1] + z[4] + z[5] + z[2] * 0.5 + z[6] > 0.5  # nada de piel en la cintura
        if parte > 0.8 and puede:
            piel[fs] = True
            continue
        if parte > 0.12 and puede:  # isla mixta: decide cara por cara
            piel[fs] = fpiel[fs] >= 0.55
        tela = fs[~piel[fs]]
        if len(tela) == 0:
            continue
        s, i_, pi = z[0] + z[1] + z[2], z[4], z[5]
        if pi > 0.3 or (i_ > 0.5 and zc[tela].max() < z_rodilla):  # zapatos, botas, calcetas
            pie_i.append(tela)
        elif s > 0.35 and s >= i_:
            sup_i.append(tela)
        elif i_ > 0.35:
            inf_i.append(tela)
        else:
            amb.append(tela)

    def media(grupos):
        if not grupos:
            return None
        fs = np.concatenate(grupos)
        return (labm[fs] * area[fs, None]).sum(0) / area[fs].sum()
    ms, mi_ = media(sup_i), media(inf_i)
    zpel = co[:, 2][np.argmax(W[:, nombres.index("Bip01 Pelvis")])]
    for tela in amb:
        m = media([tela])
        if ms is not None and mi_ is not None and abs(np.linalg.norm(m - ms) - np.linalg.norm(m - mi_)) > 8:
            (sup_i if np.linalg.norm(m - ms) < np.linalg.norm(m - mi_) else inf_i).append(tela)
        else:
            (sup_i if (zc[tela] * area[tela]).sum() / area[tela].sum() > zpel else inf_i).append(tela)
    clase[piel] = "cuerpo"
    for g in pie_i:
        clase[g] = "cuerpo"
    for g in sup_i:
        clase[g] = "sup"
    for g in inf_i:
        clase[g] = "inf"
    # reglas manuales por persona: (clase, función(centro xyz, zonas) → bool)
    for cl, regla in p.get("reglas", []):
        cen = co[tv].mean(1)
        sel = es_cuerpo & np.array([bool(regla(cen[i], Fz[i], clase[i])) for i in range(nP)])
        clase[sel] = cl
    return clase, dict(tuv=tuv, mi=mi, mats=mats, piel=piel, tv=tv, zc=zc, clase=clase, co=co)


def caras_boca_ojo(datos):
    """Caras de la cabeza que son interior de la boca o globo ocular: las islas de UV del rincón
    inferior izquierdo de la textura que NO son la isla grande (la cara). Una caja no sirve: el
    cuello de la isla grande se mete en ese rincón (salía un parche oscuro en el cuello)."""
    if "boca_ojo" in datos:
        return datos["boca_ojo"]
    tuv, mi, mats = datos["tuv"], datos["mi"], datos["mats"]
    cab = np.nonzero(np.array([mats[i] == "head" for i in mi]))[0]
    res = np.zeros(len(mi), bool)
    if len(cab):
        uv = np.round(tuv[cab].reshape(-1, 2), 5)
        _, inv = np.unique(uv, axis=0, return_inverse=True)
        t = inv.reshape(-1, 3)
        padre = list(range(int(t.max()) + 1))

        def raiz(x):
            while padre[x] != x:
                padre[x] = padre[padre[x]]
                x = padre[x]
            return x
        for a, b, c in t:
            a = raiz(a)
            padre[raiz(b)] = a
            padre[raiz(c)] = a
        isla = np.array([raiz(x) for x in t[:, 0]])
        ids, cuenta = np.unique(isla, return_counts=True)
        grande = ids[np.argmax(cuenta)]
        cen = tuv[cab].mean(1) % 1.0
        b = BLOQUE_BOCA_OJO
        res[cab] = (isla != grande) & (cen[:, 0] < b[2]) & (1 - cen[:, 1] > b[1])
    datos["boca_ojo"] = res
    return res


def mascara_boca_ojo(datos, n):
    """Lo mismo en texeles (0..1), con un margen de 3 px."""
    im = _mascara(datos["tuv"], np.nonzero(caras_boca_ojo(datos))[0], n)
    return np.asarray(im.filter(ImageFilter.MaxFilter(7))).astype(np.float32) / 255.0


def _mascara(tuv, caras, n):
    im = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(im)
    for f in caras:
        t = tuv[f] - np.floor(tuv[f].min(0) + 1e-6)
        pts = [(float(u) * n, (1 - float(v)) * n) for u, v in t]
        d.polygon(pts, fill=255, outline=255)
    return im


def _lab_a_rgb(lab):
    """CIE Lab (…,3) → sRGB 0..1 (inversa de _lab)."""
    fy = (lab[..., 0] + 16) / 116
    fx, fz = fy + lab[..., 1] / 500, fy - lab[..., 2] / 200
    f = np.stack([fx, fy, fz], -1)
    xyz = np.where(f > 0.206893, f ** 3, (f - 16 / 116) / 7.787) * np.array([0.9505, 1.0, 1.089])
    M = np.linalg.inv(np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]))
    c = np.clip(xyz @ M.T, 0, 1)
    return np.clip(np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055), 0, 1)


def _suave(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _desenfoca(m, radio):
    """Desenfoque gaussiano de un mapa 0..1 (float)."""
    im = Image.fromarray(np.clip(m * 255 + 0.5, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(radio))).astype(np.float32) / 255.0


# El desplegado UV de la cabeza es el MISMO en todos los avatares de Rocketbox (la cara al centro
# arriba, el interior de la boca y el globo del ojo en la esquina inferior izquierda): las zonas
# se pueden señalar una sola vez, en coordenadas de imagen (x a la derecha, y hacia abajo, 0..1).
BLOQUE_BOCA_OJO = (0.0, 0.615, 0.365, 1.0)     # dientes, lengua y textura del globo ocular
# Puntos fijos de la cara en la textura de cabeza (el desplegado es el mismo en todo Rocketbox);
# coordenadas de imagen 0..1 (x0, y0, x1, y1)
CAJA_LABIOS = (0.43, 0.375, 0.57, 0.43)
CAJAS_PIEL = ((.36, .32, .43, .37), (.57, .32, .64, .37), (.45, .16, .55, .21))  # pómulos y frente
CAJAS_OJOS = ((0.385, 0.262, 0.462, 0.305), (0.538, 0.262, 0.615, 0.305))        # cuencas (el globo es otra malla)
CAJA_NARIZ = (0.455, 0.335, 0.545, 0.37)                                        # fosas
OREJAS = ((0.235, 0.36, 0.048, 0.074), (0.765, 0.36, 0.048, 0.074))              # centro y radios


def mascara_pelo(a, bloque=None):
    """Máscara 0..1 de «esto es pelo» sobre la textura de la cabeza (cabello pintado, cejas,
    pestañas, barba y bigote). a: sRGB float (n, n, 3). Devuelve (máscara, Lab de la piel).
    Combina tres pistas: color lejos del tono de piel (más oscuro, o menos rojo: los rubios),
    textura fina de mechones y, lejos del óvalo de la cara, la certeza de que ahí va el cabello."""
    n = a.shape[0]
    L = _lab(a)

    def caja(c):
        return L[int(c[1] * n):int(c[3] * n), int(c[0] * n):int(c[2] * n)].reshape(-1, 3)
    ref = np.median(np.concatenate([caja(c) for c in CAJAS_PIEL]), 0)
    dL, da, db = L[..., 0] - ref[0], L[..., 1] - ref[1], L[..., 2] - ref[2]
    rojo = np.clip(da / 14, 0, 1) * np.clip(1 - np.abs(db) / 14, 0, 1)     # labios y rubor: son piel
    dc = np.hypot(da, db) * (1 - 0.6 * rojo)
    piel = (1 - _suave(9, 20, dc)) * (1 - _suave(5, 11, -da)) * (1 - _suave(20, 36, -dL)) * (1 - _suave(12, 26, dL))
    Lg = np.clip(L[..., 0] / 100, 0, 1)
    e = _desenfoca(np.clip(np.abs(_desenfoca(Lg, 1.2) - _desenfoca(Lg, 4)) * 8, 0, 1), 5)   # energía de mechones
    m = np.clip((1 - piel) * 0.7 + _suave(0.07, 0.22, e) * 0.75 - 0.2 * piel, 0, 1)
    m = _suave(0.25, 0.75, m)
    yy, xx = np.mgrid[0:n, 0:n] / float(n)
    lejos = _suave(1.0, 1.3, np.hypot((xx - 0.5) / 0.26, (yy - 0.30) / 0.24)) * (1 - _suave(0.27, 0.33, yy))
    m = np.maximum(m, lejos * 0.92)
    def en(c, borde=0.006):
        return (_suave(c[0] - borde, c[0] + borde, xx) * (1 - _suave(c[2] - borde, c[2] + borde, xx))
                * _suave(c[1] - borde, c[1] + borde, yy) * (1 - _suave(c[3] - borde, c[3] + borde, yy)))
    m *= 1 - en(CAJA_LABIOS) * _suave(1, 5, da)
    m *= 1 - en((0.44, 0.386, 0.56, 0.424))          # la línea de la boca tampoco
    m *= 1 - en(CAJA_NARIZ)
    for c in CAJAS_OJOS:
        m *= 1 - en(c)
    for ox, oy, rx, ry in OREJAS:
        m *= _suave(0.8, 1.1, np.hypot((xx - ox) / rx, (yy - oy) / ry))
    valido = (L[..., 0] > 6).astype(np.float32)        # el borde del cuello no es pelo
    m *= np.where(yy > 0.44, _suave(0.9, 0.995, _desenfoca(valido, 6)), 1.0)
    m[L[..., 0] < 3] = 0
    if bloque is None:
        b = BLOQUE_BOCA_OJO
        m[int(b[1] * n):, :int(b[2] * n)] = 0
    else:
        m = m * (1 - bloque)
    return _desenfoca(m, 1.5), ref


def _caja(xx, yy, c, borde=0.006):
    return (_sube(c[0] - borde, c[0] + borde, xx) * (1 - _sube(c[2] - borde, c[2] + borde, xx))
            * _sube(c[1] - borde, c[1] + borde, yy) * (1 - _sube(c[3] - borde, c[3] + borde, yy)))


def _g(xx, yy, cx, cy, rx, ry):
    return np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) / 2)


def _desenfoca_rgb(a, radio):
    im = Image.fromarray(_a8(a))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(radio))).astype(np.float32) / 255.0


def _empareja(a, piel, cuanto=0.6, grueso=34.0):
    """Tono parejo: atenúa la banda media de la textura (manchas, lunares, ojeras y arrugas de
    1 a 15 mm) y deja intactos el poro fino y el modelado grande de la cara."""
    n = a.shape[0]
    solo = (piel > 0.5).astype(np.float32)            # solo la piel entra al promedio: ni ropa ni pelo la tiñen

    def medio(radio):
        den = _desenfoca(solo, radio)
        return _desenfoca_rgb(a * solo[..., None], radio) / np.maximum(den, 0.02)[..., None]
    fino, ancho = medio(n / 400.0), medio(n / grueso)
    return np.clip(a - cuanto * (fino - ancho) * (piel * solo)[..., None], 0, 1)


# Maquillaje según la claridad de la piel (L de Lab): corrimientos Lab de sombra, rubor y labio
MAQUILLAJES = (
    (68, "clara", (3, 3, 10), (0, 8, 5), (-7, 17, 2)),      # champaña, durazno, rosa
    (56, "media", (1, 5, 13), (-1, 9, 6), (-8, 16, 4)),
    (44, "canela", (-1, 6, 15), (-2, 9, 8), (-8, 15, 6)),   # bronce
    (0, "oscura", (-2, 6, 12), (-2, 8, 6), (-6, 13, 5)),
)


def embellece_cara(c, m, p, bloque):
    """Retoque de la textura de la cabeza (c: sRGB float; m: máscara de pelo). Devuelve
    (c, m, brillo): piel pareja y luminosa; en ellas, maquillaje suave (delineado difuminado,
    sombra, pestaña, rubor durazno y labio rosado con brillo) con la paleta que toca a su tono
    de piel; en ellos, ceja más poblada y, con barba3=True, barba de tres días bien recortada.
    `brillo` (0..1) marca dónde la piel puede brillar de verdad (labios): va al canal B de «cabeza_mr»."""
    n = c.shape[0]
    yy, xx = np.mgrid[0:n, 0:n] / float(n)
    valido = (c.max(2) > 0.03) & (bloque < 0.5)
    cara = (1 - m) * valido
    rasgos = np.zeros((n, n), np.float32)                    # lo que el emparejado no debe aplanar
    for k in CAJAS_OJOS:
        rasgos = np.maximum(rasgos, _caja(xx, yy, (k[0] - .01, k[1] - .006, k[2] + .01, k[3] + .004), 0.008))
    rasgos = np.maximum(rasgos, _caja(xx, yy, CAJA_LABIOS, 0.008))
    rasgos = np.maximum(rasgos, _caja(xx, yy, CAJA_NARIZ, 0.006))
    for ox, oy, rx, ry in OREJAS:
        rasgos = np.maximum(rasgos, 1 - _sube(0.8, 1.15, np.hypot((xx - ox) / rx, (yy - oy) / ry)))
    liso = float(p.get("liso", 0.0))
    if liso:                                                 # caras con líneas de expresión: se alisan
        w = (liso * cara * (1 - rasgos))[..., None]
        c = c * (1 - w) + _desenfoca_rgb(c, n / 330.0) * w
    c = _empareja(c, cara * (1 - rasgos), p.get("parejo", 0.62))
    L = _lab(c)
    ref = np.median(np.concatenate([L[int(k[1] * n):int(k[3] * n), int(k[0] * n):int(k[2] * n)].reshape(-1, 3) for k in CAJAS_PIEL]), 0)
    brillo = np.zeros((n, n), np.float32)
    # luz: pómulo, puente de la nariz, arco de cupido; y ojeras fuera
    # cejas peinadas: pelitos finos en diagonal (hacia afuera) en vez de mancha, y borde suave
    azar = np.random.RandomState(5).rand(4 * n)
    for cx, lado in ((0.42, -1), (0.58, 1)):
        ceja = _caja(xx, yy, (cx - .06, .222, cx + .06, .268), 0.005) * np.clip(m * 1.6, 0, 1)
        if ceja.max() > 0:
            hebra = azar[((xx * lado + yy * 1.7) * n * 0.9).astype(int) % len(azar)]
            L[..., 0] *= 1 + (0.34 * (hebra - 0.5) - (0.05 if p["sexo"] == "m" else 0.0)) * ceja
            m = np.where(ceja > 0, np.minimum(m, 0.35 + 0.65 * _desenfoca(m, n / 700.0)), m)
    if p.get("cejas"):                                       # cejas casi borradas: se dibujan, con pelitos
        for cx, lado in ((0.42, -1), (0.58, 1)):
            t = (xx - cx) * lado / 0.05                      # −1 (entrecejo) … +1 (cola)
            y0 = 0.2505 - 0.0045 * np.clip(t, -1, 0.5) + 0.006 * np.clip(t - 0.5, 0, 1)
            ancho = 0.0048 - 0.0022 * np.clip(t, 0, 1)
            forma = np.exp(-((yy - y0) / ancho) ** 2 / 2) * _sube(-1.15, -0.8, t) * (1 - _sube(0.95, 1.2, t))
            hebra = azar[((xx * lado + yy * 1.7) * n * 0.9).astype(int) % len(azar)]
            osc = np.clip(float(p["cejas"]) * forma * (0.45 + 0.5 * hebra), 0, 0.8) * valido
            L[..., 0] *= 1 - osc
            L[..., 1] *= 1 - 0.4 * osc
            L[..., 2] *= 1 - 0.3 * osc
    luz = (2.6 * (_g(xx, yy, .372, .312, .034, .016) + _g(xx, yy, .628, .312, .034, .016)) + 2.4 * _g(xx, yy, .5, .30, .007, .038)
           + 2.0 * _g(xx, yy, .5, .3765, .012, .005) + 3.2 * (_g(xx, yy, .425, .320, .030, .011) + _g(xx, yy, .575, .320, .030, .011)))
    L[..., 0] += luz * cara
    sal = float(np.random.RandomState(sum(ord(k) for k in p["id"])).rand())
    if p["sexo"] == "f" and p.get("maquillaje", True):
        _, nombre, sombra, rubor, labio = next(q for q in MAQUILLAJES if ref[0] >= q[0])
        fuerza = p.get("maquillaje") if isinstance(p.get("maquillaje"), (int, float)) and p.get("maquillaje") is not True else 1.0
        piel_m = valido.astype(np.float32)
        for k in CAJAS_OJOS:
            ex, ey = (k[0] + k[2]) / 2, (k[1] + k[3]) / 2
            fuera = 1 if ex > 0.5 else -1
            # sombra: del párpado a la ceja, más cargada hacia el canto externo
            g = _g(xx, yy, ex + fuera * 0.006, k[1] + 0.006, 0.036, 0.008) * piel_m * (1 - m)
            for i_ in range(3):
                L[..., i_] += sombra[i_] * 0.75 * fuerza * g
            # cuenca pintada (oscura) → su borde de arriba es la línea de pestañas
            dentro = ((L[..., 0] < ref[0] - 20) & (_caja(xx, yy, (k[0] - .008, k[1] - .004, k[2] + .008, k[3] + .004), 0.002) > 0.5)).astype(np.uint8) * 255
            hueco = Image.fromarray(dentro)
            anillo = (np.asarray(hueco.filter(ImageFilter.MaxFilter(2 * max(1, n // 400) + 1))) > 0) & (dentro == 0)
            arriba = 1 - _sube(ey - 0.004, ey + 0.006, yy)
            alas = 1 + 0.6 * _sube(0.0, 0.03, fuera * (xx - ex))                    # más grueso hacia afuera
            linea = np.clip(_desenfoca((anillo * arriba).astype(np.float32), n / 700.0) * 1.5 * alas, 0, 1) * 0.50 * fuerza
            # pestañas: la misma línea, corrida hacia arriba en hebras
            hebras = (np.random.RandomState(7).rand(n) > 0.45).astype(np.float32)[None, :]
            largo = max(2, n // 300)
            pest = np.zeros((n, n), np.float32)
            base = (anillo * arriba).astype(np.float32)
            for dz in range(1, largo + 1):
                pest[:-dz] = np.maximum(pest[:-dz], base[dz:] * (1 - dz / (largo + 1.0)))
            pest = np.clip(_desenfoca(pest * hebras, 0.6) * 1.6, 0, 1) * 0.32 * fuerza
            osc = np.clip(linea + pest, 0, 0.85)
            L[..., 0] = L[..., 0] * (1 - osc) + 14.0 * osc
            L[..., 1] *= 1 - 0.6 * osc
            L[..., 2] *= 1 - 0.6 * osc
        for cx in (0.352, 0.648):                                                   # rubor durazno
            g = _g(xx, yy, cx, 0.338, 0.046, 0.026) * cara
            for i_ in range(3):
                L[..., i_] += rubor[i_] * 0.85 * fuerza * g
        lm = _caja(xx, yy, (CAJA_LABIOS[0] - .01, CAJA_LABIOS[1] - .004, CAJA_LABIOS[2] + .01, CAJA_LABIOS[3] + .004), 0.006)
        lm = _desenfoca((lm * _sube(2.5, 8.0, L[..., 1] - ref[1])).astype(np.float32), n / 500.0)   # donde ya es labio
        ya = float(np.median(L[..., 1][lm > 0.5]) - ref[1]) if (lm > 0.5).any() else 0.0    # ¿ya venía pintado?
        fl = float(np.clip(1 - (ya - 12) / 14.0, 0.2, 1))
        if ya > 15:
            L[..., 1] -= (ya - 15) * 0.8 * lm                # carmín de oficina → rosa natural
            L[..., 0] += (ya - 15) * 0.7 * lm
        for i_ in range(3):
            L[..., i_] += labio[i_] * 0.62 * fuerza * fl * lm
        L[..., 0] += 4.0 * _g(xx, yy, .5, .413, .020, .005) * lm                    # brillo del labio inferior
        brillo = np.maximum(brillo, lm)
    elif p["sexo"] == "m":
        if p.get("barba3"):
            dx = np.abs(xx - 0.5)
            tope = np.where(dx < 0.06, 0.350, 0.392 - 0.034 * np.clip((dx - 0.06) / 0.14, 0, 1))   # bigote; de la comisura a la patilla
            zona = (_sube(tope - 0.010, tope + 0.026, yy) * (1 - _sube(0.455, 0.520, yy)) * (1 - _sube(0.170, 0.225, dx)))
            zona *= 1 - 1.0 * _g(xx, yy, 0.5, 0.403, 0.036, 0.011)                   # labios (suave, sin caja)
            zona = _desenfoca(np.clip(zona, 0, 1).astype(np.float32), n / 170.0)
            zona *= (1 - _caja(xx, yy, CAJA_NARIZ, 0.006)) * valido * (1 - m)
            for ox, oy, rx, ry in OREJAS:
                zona *= _sube(0.9, 1.4, np.hypot((xx - ox) / rx, (yy - oy) / ry))
            pelos = _desenfoca((np.random.RandomState(11).rand(n, n) > 0.52).astype(np.float32), 0.55)
            fuerza = float(p.get("barba3")) if p.get("barba3") is not True else 1.0
            osc = zona * (0.09 + 0.22 * pelos) * fuerza
            L[..., 0] *= 1 - osc
            L[..., 1] *= 1 - 0.5 * osc
            L[..., 2] *= 1 - 0.6 * osc
            m = np.maximum(m, zona * 0.45 * pelos * fuerza)
    return np.clip(_lab_a_rgb(L), 0, 1).astype(np.float32), m.astype(np.float32), brillo


def _cose_cuello(c, cuerpo, datos, m):
    """La piel de la cabeza (que baja hasta el escote) y la del cuerpo vienen de texturas distintas:
    tras el retoque quedaba un escalón de tono en la costura (un «babero» más claro en el pecho).
    Mide la diferencia en los vértices de la costura y la reparte por el cuello de la cabeza."""
    tv, tuv, co = datos["tv"], datos["tuv"], datos["co"]
    cab = np.array([datos["mats"][i] == "head" for i in datos["mi"]])
    de_cabeza = {}
    for f in np.nonzero(cab)[0]:
        for k in range(3):
            de_cabeza.setdefault(tuple(np.round(co[tv[f, k]], 4)), tuv[f, k])
    pares = []
    for f in np.nonzero(datos["piel"] & ~cab)[0]:
        for k in range(3):
            uv = de_cabeza.get(tuple(np.round(co[tv[f, k]], 4)))
            if uv is not None:
                pares.append((uv, tuv[f, k]))
    if len(pares) < 4:
        return c
    n1, n2 = c.shape[0], cuerpo.shape[0]

    def toma(img, uv, n):
        x = int(np.clip((uv[0] % 1.0) * n, 2, n - 3))
        y = int(np.clip((1 - uv[1] % 1.0) * n, 2, n - 3))
        return img[y - 2:y + 3, x - 2:x + 3].reshape(-1, 3).mean(0)
    d = np.median([_lab(toma(cuerpo, b, n2)[None])[0] - _lab(toma(c, a, n1)[None])[0] for a, b in pares], 0)
    im = Image.new("L", (n1, n1), 0)
    dib = ImageDraw.Draw(im)
    r = max(2, n1 // 200)
    for a, _ in pares:
        x, y = (a[0] % 1.0) * n1, (1 - a[1] % 1.0) * n1
        dib.ellipse((x - r, y - r, x + r, y + r), fill=255)
    w = _desenfoca(np.asarray(im).astype(np.float32) / 255.0, n1 * 0.045)
    w = np.clip(w / max(float(w.max()), 1e-6) * 1.8, 0, 1) * (1 - m) * (c.max(2) > 0.03)
    L = _lab(c)
    L += w[..., None] * d
    return np.clip(_lab_a_rgb(L), 0, 1).astype(np.float32)


def _cambia_tono(a, peso, d):
    """Desplaza el tono (Lab) de la imagen sRGB `a` donde `peso` (0..1) lo indique."""
    L = _lab(a)
    L += np.asarray(d, dtype=np.float32)[None, None, :] * peso[..., None]
    L[..., 0] = np.clip(L[..., 0], 0, 100)
    return _lab_a_rgb(L)


def _tinte_pelo(a, peso, destino, fuerza=1.0):
    """Lleva el pelo (donde `peso`) al color `destino` (#hex) conservando el dibujo de los mechones."""
    if peso.sum() < 1:
        return a
    L = _lab(a)
    medio = (L * peso[..., None]).reshape(-1, 3).sum(0) / peso.sum()
    h = hexa(destino).lstrip("#")
    meta = _lab(np.array([[int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]]))[0]
    k = float(np.clip((meta[0] + 12) / (medio[0] + 12), 0.45, 1.5))     # el contraste acompaña a la claridad
    N = np.empty_like(L)
    N[..., 0] = np.clip(meta[0] + (L[..., 0] - medio[0]) * k, 0, 100)
    N[..., 1] = meta[1] + (L[..., 1] - medio[1]) * 0.4
    N[..., 2] = meta[2] + (L[..., 2] - medio[2]) * 0.4
    w = (peso * fuerza)[..., None]
    return _lab_a_rgb(L * (1 - w) + N * w)


def _rugosidad(brillo):
    """Mapa especular de Rocketbox (0..1; piel ≈ 0.1–0.3, tela ≈ 0.03) → rugosidad de glTF."""
    return np.clip(0.95 - 1.0 * np.sqrt(np.clip(brillo, 0, 1)), 0.22, 0.95)


def _normales(p, clave):
    """Mapa de normales de Rocketbox reducido a TEX_N y renormalizado (float 0..1, (n, n, 3))."""
    r = textura_de(p, clave, "normal")
    if not r:
        v = np.zeros((TEX_N, TEX_N, 3), np.float32)
        v[..., :2], v[..., 2] = 0.5, 1.0
        return v
    v = np.asarray(Image.open(r).convert("RGB").resize((TEX_N, TEX_N), Image.LANCZOS)).astype(np.float32) / 127.5 - 1.0
    v /= np.maximum(np.linalg.norm(v, axis=2, keepdims=True), 1e-6)
    return v * 0.5 + 0.5


def _brillo(p, clave):
    r = textura_de(p, clave, "specular")
    if not r:
        return np.full((TEX_N, TEX_N), 0.05, np.float32)
    return np.asarray(Image.open(r).convert("L").resize((TEX_N, TEX_N), Image.LANCZOS)).astype(np.float32) / 255.0


def _a8(a):
    return (np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)


def _guarda_webp(im, ruta, calidad=80):
    im.save(ruta, "WEBP", quality=calidad, method=6, alpha_quality=88, exact=True)
    return (ruta, "image/webp")


def _guarda_jpg444(im, ruta, calidad=88):
    im.save(ruta, "JPEG", quality=calidad, subsampling=0, optimize=True)   # 4:4:4: los canales llevan datos distintos
    return (ruta, "image/jpeg")


def texturas(p, clase, datos, depura=False):
    """Prepara las texturas. Devuelve (rutas, fin):
       rutas: {clave del FBX: imagen chica de relleno} — solo para que Blender exporte los UV;
       fin:   {nombre: (ruta, mime)} — lo que de verdad se incrusta en el GLB (lo hace parchea_glb):
              cuerpo / cabeza / pelo (color, WebP), cuerpo_n / cabeza_n (normales, JPEG 4:4:4) y
              cuerpo_mr / cabeza_mr (G = rugosidad; R = máscara de pelo en la cabeza; B = 0)."""
    os.makedirs(TMP, exist_ok=True)
    rutas, fin = {}, {}
    tuv = datos["tuv"]
    pid = p["id"]

    def relleno(clave, im):
        rutas[clave] = os.path.join(TMP, "%s_%s_relleno.png" % (pid, clave))
        im.resize((64, 64)).save(rutas[clave])
    # ── cuerpo: la ropa pasa a gris claro (el color lo pone el material) ──
    src = Image.open(textura_de(p, "body")).convert("RGB")
    n = src.size[0]
    a = np.asarray(src).astype(np.float32) / 255.0
    L = a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    m_c = np.asarray(_mascara(tuv, np.nonzero(clase == "cuerpo")[0], n)) > 0
    prendas = [k for k in ("sup", "inf") if (clase == k).any()]
    mk = {k: _mascara(tuv, np.nonzero(clase == k)[0], n) for k in prendas}
    if p["sup"] == p["inf"] and len(prendas) == 2:  # vestido: una sola prenda
        r1, r2 = (np.percentile(L[np.asarray(mk[k]) > 0], 92) for k in ("sup", "inf"))
        if abs(r1 - r2) < 0.12 * max(r1, r2) or p.get("vestido_entero"):
            junta = np.maximum(np.asarray(mk["sup"]), np.asarray(mk["inf"]))   # ya era de una pieza
            mk = {"sup": Image.fromarray(junta)}
        # si no (blusa y falda de telas distintas), cada zona se aclara por separado: así las
        # dos quedan del mismo tono y, con el mismo material y el cinturón, se leen como vestido
    out = a.copy()
    mp = np.asarray(_mascara(tuv, np.nonzero(datos["piel"])[0], n).filter(ImageFilter.MaxFilter(5))).astype(np.float32) / 255.0
    if p.get("bella") is not False:
        out = _empareja(out, mp, *p.get("piel_cuerpo", (0.5, 34.0)))   # brazos, piernas y escote sin manchas
    if p.get("tono"):   # variante de tez: solo donde hay piel
        out = _cambia_tono(out, mp, p["tono"])
    for k, im in mk.items():
        nuc = np.asarray(im) > 0
        if not nuc.any():
            continue
        otras = m_c.copy()
        for k2, im2 in mk.items():
            if k2 != k:
                otras |= np.asarray(im2) > 0
        dil = (np.asarray(im.filter(ImageFilter.MaxFilter(7))) > 0) & ~(otras & ~nuc)
        ref = np.percentile(L[nuc], 92)
        if p["sup"] == p["inf"] and len(mk) == 2:      # blusa y falda de un vestido: misma claridad media
            ref = max(ref * 0.55, np.median(L[nuc]) / 0.80)
        g = np.clip(L / max(ref, 0.012 if len(mk) == 2 and p["sup"] == p["inf"] else 0.04), 0, 1) ** 0.85
        g = 0.12 + 0.88 * g  # nunca negro del todo: que el tinte siempre se note
        if p["sup"] == p["inf"] and len(mk) == 2:      # …y de verdad la misma (una falda casi negra, aclarada, es puro ruido)
            if ref < 0.12:
                g = _desenfoca(g, n / 600.0)
            g = np.clip(g * (0.84 / max(float(g[nuc].mean()), 0.05)), 0, 1)
        if p.get("bella") is not False:    # tela limpia: fuera las manchas grandes (desgaste, mugre); los pliegues se quedan
            solo = nuc.astype(np.float32)

            def medio(radio):
                return _desenfoca(g * solo, radio) / np.maximum(_desenfoca(solo, radio), 0.02)
            if k == "inf" or p.get("tela_lisa"):     # mezclilla gastada: también fuera las vetas medianas
                g = np.clip(g - p.get("tela_limpia", 0.7) * (medio(n / 130.0) - medio(n / 6.0)) * solo, 0.1, 1)
            else:
                g = np.clip(g - p.get("tela_limpia", 0.6) * (medio(n / 56.0) - medio(n / 7.0)) * solo, 0.1, 1)
        if depura:
            g = np.ones_like(g)
        out[dil] = g[dil][:, None]
    nrm, rug = _normales(p, "body"), _rugosidad(_brillo(p, "body"))
    if p.get("sin_botas"):
        # Botas a la rodilla en una isla tropical: la caña se pinta de piel (queda pierna y zapato).
        # Es pintura, no geometría: de cerca la pantorrilla es un poco más gruesa de lo natural.
        alto = p["sin_botas"] if p["sin_botas"] is not True else 0.125
        cana = (datos["clase"] == "cuerpo") & ~datos["piel"] & (datos["zc"] > alto)
        cana &= np.array([datos["mats"][i] == "body" for i in datos["mi"]])
        if cana.any():
            mb = np.asarray(_mascara(tuv, np.nonzero(cana)[0], n).filter(ImageFilter.MaxFilter(5))).astype(np.float32) / 255.0
            tono_piel = np.median(_lab(out)[mp > 0.9], 0)
            Lb = out @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
            suave = _desenfoca(Lb * mb, n / 90.0) / np.maximum(_desenfoca(mb, n / 90.0), 0.02)
            suave = suave / max(float(np.median(suave[mb > 0.5])), 1e-3)
            lab = np.zeros(out.shape, np.float32)
            lab[...] = tono_piel
            lab[..., 0] *= np.clip(0.55 + 0.45 * suave, 0.86, 1.07)
            out = out * (1 - mb[..., None]) + np.clip(_lab_a_rgb(lab), 0, 1) * mb[..., None]
            mbn = np.asarray(Image.fromarray(_a8(mb)).resize((TEX_N, TEX_N), Image.LANCZOS)).astype(np.float32) / 255.0
            nrm = nrm * (1 - mbn[..., None]) + np.array([0.5, 0.5, 1.0], np.float32) * mbn[..., None]
            rug = rug * (1 - mbn) + 0.58 * mbn
            datos["piel"] = datos["piel"] | cana
    cuerpo = Image.fromarray(_a8(out)).resize((TEX, TEX), Image.LANCZOS)
    relleno("body", cuerpo)
    fin["cuerpo"] = _guarda_webp(cuerpo, os.path.join(TMP, pid + "_cuerpo.webp"))
    fin["cuerpo_n"] = _guarda_jpg444(Image.fromarray(_a8(nrm)), os.path.join(TMP, pid + "_cuerpo_n.jpg"))
    mr = np.zeros((TEX_N, TEX_N, 3), np.float32)
    mr[..., 1] = rug
    fin["cuerpo_mr"] = _guarda_jpg444(Image.fromarray(_a8(mr)), os.path.join(TMP, pid + "_cuerpo_mr.jpg"), 84)
    # ── cabeza ──
    cab = textura_de(p, "head")
    tinte = p.get("pelo_color")
    if cab:
        c = np.asarray(Image.open(cab).convert("RGB").resize((TEX, TEX), Image.LANCZOS)).astype(np.float32) / 255.0
        bloque = mascara_boca_ojo(datos, c.shape[0])
        m, ref = mascara_pelo(c, bloque)
        if p.get("tono"):
            yy, xx = np.mgrid[0:TEX, 0:TEX] / float(TEX)
            # la sombra de barba entra a la máscara de pelo: sin esto la quijada se quedaba con el tono viejo
            piel = np.maximum(1 - m, _caja(xx, yy, (0.33, 0.335, 0.67, 0.50), 0.012)) * (c.max(2) > 0.02) * (bloque < 0.5)
            c = _cambia_tono(c, piel.astype(np.float32), p["tono"])
        brillo = np.zeros_like(m)
        if p.get("bella") is not False:
            c, m, brillo = embellece_cara(c, m, p, bloque)
            c = _cose_cuello(c, out, datos, m)
        if tinte:
            c = _tinte_pelo(c, m, tinte, p.get("pelo_fuerza", 1.0))
        cabeza = Image.fromarray(_a8(c))
        relleno("head", cabeza)
        fin["cabeza"] = _guarda_webp(cabeza, os.path.join(TMP, pid + "_cabeza.webp"))
        nrm = _normales(p, "head")
        if p.get("liso") and p.get("bella") is not False:
            nrm = nrm + (np.array([0.5, 0.5, 1.0], np.float32) - nrm) * min(1.0, float(p["liso"]) * 0.8)
        fin["cabeza_n"] = _guarda_jpg444(Image.fromarray(_a8(nrm)), os.path.join(TMP, pid + "_cabeza_n.jpg"))
        mr = np.zeros((TEX_N, TEX_N, 3), np.float32)
        mr[..., 0] = np.asarray(Image.fromarray(_a8(m)).resize((TEX_N, TEX_N), Image.LANCZOS)).astype(np.float32) / 255.0
        mr[..., 1] = _rugosidad(_brillo(p, "head"))
        mr[..., 2] = np.asarray(Image.fromarray(_a8(brillo)).resize((TEX_N, TEX_N), Image.LANCZOS)).astype(np.float32) / 255.0
        fin["cabeza_mr"] = _guarda_jpg444(Image.fromarray(_a8(mr)), os.path.join(TMP, pid + "_cabeza_mr.jpg"), 84)
        if depura:
            Image.fromarray(_a8(mr)).save(os.path.join(TMP, pid + "_cabeza_mr_depura.png"))
    # ── tarjetas de pelo ──
    op = textura_de(p, "opacity")
    if op:
        im = Image.open(op).convert("RGBA")
        b = np.asarray(im).astype(np.float32) / 255.0
        pre = b.copy()
        pre[..., :3] *= pre[..., 3:4]
        w, h = im.size
        t = min(TEX, w)
        chico = np.asarray(Image.fromarray(_a8(pre)).resize((t, t * h // w), Image.LANCZOS)).astype(np.float32) / 255.0
        al = chico[..., 3:4]
        rgb = np.where(al > 1e-3, chico[..., :3] / np.maximum(al, 1e-3), 0)
        # donde no hay pelo, el color medio del pelo (evita halos oscuros al filtrar)
        peso = al[..., 0]
        medio = (rgb * al).reshape(-1, 3).sum(0) / max(peso.sum(), 1e-6)
        rgb = np.clip(np.where(al > 0.02, rgb, medio), 0, 1)
        # los bordes casi transparentes traen color basura (salían como puntos blancos en el pelo):
        # ahí va el color del pelo vecino
        firme = (peso > 0.35).astype(np.float32)
        den = _desenfoca(firme, 3.0)
        vecino = np.where(den[..., None] > 0.03, _desenfoca_rgb(rgb * firme[..., None], 3.0) / np.maximum(den, 0.03)[..., None], medio)
        t = _sube(0.2, 0.45, peso)[..., None]
        rgb = np.clip(rgb * t + vecino * (1 - t), 0, 1)
        if tinte:
            rgb = _tinte_pelo(rgb.astype(np.float32), np.ones_like(peso), tinte, p.get("pelo_fuerza", 1.0))
        sal = Image.fromarray(_a8(np.concatenate([rgb, al], -1)))
        relleno("opacity", sal)
        fin["pelo"] = _guarda_webp(sal, os.path.join(TMP, pid + "_pelo.webp"), 80)
    return rutas, fin


def _material(nombre, ruta, color=None, alfa=False, rugosidad=0.75):
    m = bpy.data.materials.new(nombre)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    bsdf = [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"][0]
    img = None
    for i in bpy.data.images:
        if i.filepath == ruta:
            img = i
    if img is None:
        img = bpy.data.images.load(ruta)
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    salida = tex.outputs["Color"]
    if color is not None:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs[0].default_value = 1.0
        nt.links.new(salida, mix.inputs[6])
        mix.inputs[7].default_value = (*color, 1.0)
        salida = mix.outputs[2]
    nt.links.new(salida, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rugosidad
    bsdf.inputs["Metallic"].default_value = 0.0
    if alfa:
        nt.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        m.use_backface_culling = False
    return m


COLORES_DEPURA = {"camisa": "#ff2020", "pantalon": "#2040ff", "falda": "#20c0ff", "vestido": "#ff20ff"}


def viste(p, malla, clase, datos, rutas, depura=False):
    """Crea los materiales finales y reparte las caras. Devuelve la lista de nombres."""
    me = malla.data
    mats_fbx = datos["mats"]
    mi = datos["mi"]
    orden = ["cuerpo", "cabeza", "pelo"]
    for k in (p["sup"], p["inf"]) + PIEZAS:
        if k not in orden:
            orden.append(k)
    creado = {}

    def mat(nombre):
        if nombre not in creado:
            if nombre == "cuerpo":
                creado[nombre] = _material("cuerpo", rutas["body"], rugosidad=0.7)
            elif nombre == "cabeza":
                creado[nombre] = _material("cabeza", rutas["head"], rugosidad=0.65)
            elif nombre == "pelo":
                creado[nombre] = _material("pelo", rutas["opacity"], alfa=True, rugosidad=0.6)
            elif nombre in PIEZAS:
                creado[nombre] = _material(nombre, rutas["body"], rugosidad=0.5)
            else:
                c = COLORES_DEPURA[nombre] if depura else p["colores"][nombre]
                creado[nombre] = _material(nombre, rutas["body"], color=hexa_lineal(c), rugosidad=0.8)
        return creado[nombre]
    destino = []
    for f in range(len(me.polygons)):
        c = clase[f]
        if c == "otro":
            k = mats_fbx[mi[f]]
            destino.append({"head": "cabeza", "opacity": "pelo"}.get(k, k if k in PIEZAS else "cuerpo"))
        elif c == "sup":
            destino.append(p["sup"])
        elif c == "inf":
            destino.append(p["inf"])
        else:
            destino.append("cuerpo")
    usados = [n for n in orden if n in set(destino)]
    while len(me.materials):
        me.materials.pop(index=0)
    for n in usados:
        me.materials.append(mat(n))
    idx = np.array([usados.index(d) for d in destino], dtype=np.int32)
    me.polygons.foreach_set("material_index", idx)
    me.update()
    return usados


# ───────────────────────────────── zonas, uniforme y anteojos ─────────────────────────────────

# Materiales de las piezas añadidas (no vienen de Rocketbox):
#   bordado  parche «Isla La Encantada» ceñido al pecho izquierdo (textura propia con alfa, UV 0–1)
#   placa    placa metálica del nombre en el pecho derecho (UV 0–1: la web dibuja ahí el nombre)
#   vivo     cinturón del vestido, del segundo tono del uniforme
#   armazon / cristal   anteojos (objeto rígido «lentes» colgado del hueso «cabeza»)
PIEZAS = ("bordado", "placa", "vivo")
FUENTES_TTF = {
    "serif": "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf",
    "palo": "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",
}
BORDADO_M = (0.112, 0.070)    # ancho y alto del parche bordado, en metros
PLACA_M = (0.068, 0.021)      # ancho y alto de la placa del nombre


def textura_bordado(ruta, lado=512):
    """Dibuja el bordado del uniforme: monograma (aro con «IE» y un destello) y debajo
    ISLA / LA ENCANTADA. Sale en blanco con alfa (el color del hilo lo pone el material, el
    tono «vivo») y con el rayado diagonal de la puntada en la claridad."""
    from PIL import ImageFont
    w, h = lado, int(round(lado * BORDADO_M[1] / BORDADO_M[0]))
    S = 4                                      # se dibuja 4× y se reduce: bordes limpios
    im = Image.new("L", (w * S, h * S), 0)
    d = ImageDraw.Draw(im)

    def fuente(cual, px):
        try:
            return ImageFont.truetype(FUENTES_TTF[cual], int(px * S))
        except Exception:
            return ImageFont.load_default(int(px * S))

    def texto(t, cy, px, cual, espacio, ancho_max=None):
        f = fuente(cual, px)
        anchos = [d.textlength(c, font=f) for c in t]
        total = sum(anchos) + espacio * S * (len(t) - 1)
        if ancho_max and total > ancho_max * S:
            return texto(t, cy, px * ancho_max * S / total, cual, espacio * ancho_max * S / total)
        x = (w * S - total) / 2
        for c, a in zip(t, anchos):
            d.text((x, cy * S), c, font=f, fill=255, anchor="lm")
            x += a + espacio * S
    # monograma
    cx, cy, r = w / 2, h * 0.27, h * 0.215
    g = max(2.0, h * 0.011)
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], outline=255, width=int(g * S))
    f = fuente("serif", r * 1.18)
    d.text((cx * S, (cy + r * 0.02) * S), "IE", font=f, fill=255, anchor="mm")
    ex, ey, er = cx + r * 0.80, cy - r * 0.80, r * 0.34       # destello de cuatro puntas
    d.ellipse([(ex - er * 0.75) * S, (ey - er * 0.75) * S, (ex + er * 0.75) * S, (ey + er * 0.75) * S], fill=0)
    d.polygon([((ex + er * a) * S, (ey + er * b) * S) for a, b in
               ((0, -1), (.2, -.2), (1, 0), (.2, .2), (0, 1), (-.2, .2), (-1, 0), (-.2, -.2))], fill=255)
    # letrero (dos renglones, versales espaciadas: se lee de lejos mejor que una cursiva)
    texto("ISLA", h * 0.610, h * 0.170, "palo", h * 0.075)
    texto("LA ENCANTADA", h * 0.845, h * 0.190, "palo", h * 0.028, ancho_max=w * 0.95)
    al = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w]
    hilo = 0.86 + 0.14 * np.sin((xx + yy) * 2 * math.pi / 3.2)       # puntada de satén en diagonal
    rgb = np.repeat(hilo[..., None], 3, 2)
    Image.fromarray(_a8(np.concatenate([rgb, al[..., None]], -1))).save(ruta, optimize=True)
    return (ruta, "image/png")


def marca_zonas(malla, W, nombres, datos):
    """Atributo por vértice «_ZONA» (x = piel, y = globo del ojo, z = sombra propia 0..1) que usa
    el molde de la web: poro y dispersión solo en la piel, córnea brillante solo en los ojos y
    los ojos más oscuros bajo el párpado. Devuelve los vértices de cada ojo."""
    me = malla.data
    nV = len(me.vertices)
    co = np.zeros(nV * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    tv, tuv, mi, mats = datos["tv"], datos["tuv"], datos["mi"], datos["mats"]
    Z = np.zeros((nV, 3), np.float32)
    Z[:, 2] = 1.0
    Z[np.unique(tv[datos["piel"]]), 0] = 1.0
    cab = np.array([mats[i] == "head" for i in mi])
    Z[np.unique(tv[cab]), 0] = 1.0
    vb = np.unique(tv[caras_boca_ojo(datos)])              # interior de la boca: ni piel ni luz
    Z[vb, 0], Z[vb, 2] = 0.0, 0.5
    ojos = []
    for lado in ("L", "R"):
        vs = np.nonzero(W[:, nombres.index("Bip01 %sEye" % lado)] > 0.5)[0]
        ojos.append(vs)
        if not len(vs):
            continue
        d = co[vs] - co[vs].mean(0)
        d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
        frente, arriba = -d[:, 1], d[:, 2]             # el personaje mira a −Y
        Z[vs, 0], Z[vs, 1] = 0.0, 1.0
        Z[vs, 2] = np.clip(1.0 - 0.95 * np.clip(arriba - 0.05, 0, 1) - 0.2 * np.clip(0.9 - frente, 0, 1), 0.45, 1.0)
    at = me.attributes.new("_ZONA", "FLOAT_VECTOR", "POINT")
    at.data.foreach_set("vector", Z.ravel())
    return ojos


def _pesos_en(malla, nombres_g, cara, punto):
    """Pesos {grupo: peso} interpolados en un punto de un triángulo de la malla."""
    from mathutils.interpolate import poly_3d_calc
    me = malla.data
    vs = list(me.polygons[cara].vertices)
    w = poly_3d_calc([me.vertices[i].co for i in vs], punto)
    res = {}
    for i, wi in zip(vs, w):
        for g in me.vertices[i].groups:
            res[nombres_g[g.group]] = res.get(nombres_g[g.group], 0.0) + g.weight * wi
    return res


def _agrega(malla, verts, caras, uvs, pesos_v, material, suave=True):
    """Une a la malla una pieza nueva de triángulos: material propio, UV por esquina (cara, 3, 2)
    y pesos por vértice ({grupo: peso})."""
    me0 = malla.data
    me = bpy.data.meshes.new("pieza")
    me.from_pydata([tuple(float(x) for x in v) for v in verts], [], [tuple(int(x) for x in c) for c in caras])
    capa = me.uv_layers.new(name=me0.uv_layers.active.name)
    capa.data.foreach_set("uv", np.asarray(uvs, dtype=np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [suave] * len(me.polygons))
    me.materials.append(material)
    me.update()
    o = bpy.data.objects.new("pieza", me)
    bpy.context.scene.collection.objects.link(o)
    for i, d in enumerate(pesos_v):
        for nombre, w in d.items():
            if w > 1e-4:
                g = o.vertex_groups.get(nombre) or o.vertex_groups.new(name=nombre)
                g.add([i], float(w), "REPLACE")
    for x in bpy.data.objects:
        x.select_set(False)
    o.select_set(True)
    malla.select_set(True)
    bpy.context.view_layer.objects.active = malla
    bpy.ops.object.join()


def _mat_simple(nombre):
    m = bpy.data.materials.new("x_" + nombre)
    return m


def pon_insignias(p, arm, malla):
    """Uniforme del personal. Añade a la malla (en la pose original, mirando a −Y):
       · «bordado»: parche de 11 × 7 cm ceñido a la prenda sobre el pecho izquierdo;
       · «placa»: plaquita rígida de 6.8 × 2.1 cm en el pecho derecho (UV 0–1 en su frente);
       · «vivo»: en los vestidos, un cinturón que además disimula la unión de blusa y falda.
       Cada vértice hereda los pesos del punto de la prenda sobre el que cae."""
    from mathutils.bvhtree import BVHTree
    me = malla.data
    arbol = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(q.vertices) for q in me.polygons])
    ng = {g.index: g.name for g in malla.vertex_groups}
    hueso = lambda n: arm.data.bones[n].head_local
    cuello = hueso("Bip01 Neck")
    mujer = p["sexo"] == "f"
    baja, lado = p.get("pecho", (0.118 if mujer else 0.128, 0.086))

    def de_frente(x, z):
        loc, nor, cara, _ = arbol.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
        return loc, nor, cara
    # ── bordado ──
    cols, filas = 8, 5
    an, al = BORDADO_M
    cx, cz = lado, cuello.z - baja
    Y = np.full((filas + 1, cols + 1), np.nan)
    toca = {}
    for j in range(filas + 1):
        for i in range(cols + 1):
            x, z = cx + (i / cols - 0.5) * an, cz + (j / filas - 0.5) * al
            loc, nor, cara = de_frente(x, z)
            if loc is not None:
                Y[j, i] = loc.y
                toca[(j, i)] = (loc, cara)
    assert len(toca) > (filas + 1) * (cols + 1) * 0.8, "el bordado no encuentra el pecho"
    Y[np.isnan(Y)] = np.nanmean(Y)
    S = Y.copy()
    for _ in range(3):                                  # suaviza: que no copie cada arruga ni la solapa
        B = np.pad(S, 1, mode="edge")
        S = 0.5 * S + 0.5 * (B[:-2, 1:-1] + B[2:, 1:-1] + B[1:-1, :-2] + B[1:-1, 2:]) / 4
    Yf = np.minimum(S, Y) - 0.0028
    centro = toca.get((filas // 2, cols // 2)) or next(iter(toca.values()))
    verts, pesos_v, idx = [], [], {}
    for j in range(filas + 1):
        for i in range(cols + 1):
            idx[(j, i)] = len(verts)
            verts.append((cx + (i / cols - 0.5) * an, Yf[j, i], cz + (j / filas - 0.5) * al))
            loc, cara = toca.get((j, i), centro)
            pesos_v.append(_pesos_en(malla, ng, cara, loc))
    caras, uvs = [], []
    for j in range(filas):
        for i in range(cols):
            a, b, c, d = (j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)
            for tri in ((a, b, c), (a, c, d)):
                caras.append([idx[k] for k in tri])
                uvs.append([(k[1] / cols, k[0] / filas) for k in tri])
    _agrega(malla, verts, caras, uvs, pesos_v, _mat_simple("bordado"))
    # ── placa del nombre ──
    px, pz = -lado, cz + p.get("placa_dz", 0.0)
    loc, nor, cara = de_frente(px, pz)
    assert loc is not None, "la placa no encuentra el pecho"
    ns, frente = [nor], loc.y
    for dx, dz in ((0.025, 0), (-0.025, 0), (0, 0.008), (0, -0.008)):
        l2, n2, _c = de_frente(px + dx, pz + dz)
        if l2 is not None:
            ns.append(n2)
            frente = min(frente, l2.y)
    loc = Vector((loc.x, min(loc.y, frente + 0.004), loc.z))    # que ninguna esquina se hunda en la tela
    n = sum(ns, Vector()).normalized()
    if n.y > 0:
        n = -n
    n = (n + Vector((0, -1.2, 0))).normalized()         # casi de frente: que el nombre se lea
    r = Vector((0, 0, 1)).cross(n).normalized()
    u = n.cross(r).normalized()
    w = _pesos_en(malla, ng, cara, de_frente(px, pz)[0])
    a, b, bisel = PLACA_M[0] / 2, PLACA_M[1] / 2, 0.0013
    base = loc + n * 0.0006

    def pt(x, y, d):
        return base + r * x + u * y + n * d
    verts, caras, uvs = [], [], []

    def cuad(pts, uv4):
        k = len(verts)
        verts.extend(pts)
        caras.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
        uvs.extend([[uv4[0], uv4[1], uv4[2]], [uv4[0], uv4[2], uv4[3]]])
    ei = [(-a + bisel, -b + bisel), (a - bisel, -b + bisel), (a - bisel, b - bisel), (-a + bisel, b - bisel)]
    eo = [(-a, -b), (a, -b), (a, b), (-a, b)]
    uv_de = lambda q: (q[0] / (2 * a) + 0.5, q[1] / (2 * b) + 0.5)
    cuad([pt(x, y, 0.0042) for x, y in ei], [uv_de(q) for q in ei])
    for k in range(4):
        k2 = (k + 1) % 4
        cuad([pt(*eo[k], 0.0030), pt(*eo[k2], 0.0030), pt(*ei[k2], 0.0042), pt(*ei[k], 0.0042)],
             [uv_de(eo[k]), uv_de(eo[k2]), uv_de(ei[k2]), uv_de(ei[k])])
        cuad([pt(*eo[k], -0.002), pt(*eo[k2], -0.002), pt(*eo[k2], 0.0030), pt(*eo[k], 0.0030)],
             [uv_de(eo[k]), uv_de(eo[k2]), uv_de(eo[k2]), uv_de(eo[k])])
    _agrega(malla, verts, caras, uvs, [w] * len(verts), _mat_simple("placa"), suave=False)
    # ── cinturón (vestidos) ──
    if p["sup"] == p["inf"] and p.get("cinturon", True):
        me = malla.data
        arbol = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(q.vertices) for q in me.polygons])
        pel, esp = hueso("Bip01 Pelvis"), hueso("Bip01 Spine1")
        N = 32

        def contorno(z):
            pts = []
            for k in range(N):
                ang = 2 * math.pi * k / N
                d = Vector((math.cos(ang), math.sin(ang), 0))
                o, lejos, ult = Vector((0.0, pel.y, z)), 0.0, None
                while lejos < 0.27:                    # el último impacto hacia afuera: la prenda
                    l2, n2, c2, dd = arbol.ray_cast(o, d, 0.27 - lejos)
                    if l2 is None:
                        break
                    ult = (l2, c2)
                    lejos += dd + 1e-4
                    o = l2 + d * 1e-4
                pts.append(ult)
            return pts
        mejor = None
        for z in np.arange(pel.z + 0.07, max(esp.z + 0.06, pel.z + 0.2), 0.01):
            c = contorno(float(z))
            if any(q is None for q in c):
                continue
            largo = sum(math.hypot(q[0].x, q[0].y - pel.y) for q in c)
            if mejor is None or largo < mejor[0]:
                mejor = (largo, float(z))
        zc = p.get("cintura_z", mejor[1] if mejor else pel.z + 0.12)
        alto = 0.030
        verts, pesos_v, caras, uvs = [], [], [], []
        for j, (dz, sale) in enumerate(((-alto / 2, 0.0030), (0.0, 0.0060), (alto / 2, 0.0030))):
            c = contorno(zc + dz)
            for k in range(N):
                ang = 2 * math.pi * k / N
                d = Vector((math.cos(ang), math.sin(ang), 0))
                q = c[k] or (Vector((0, pel.y, zc + dz)) + d * 0.15, 0)
                verts.append(q[0] + d * sale)
                pesos_v.append(_pesos_en(malla, ng, q[1], q[0]))
        for j in range(2):
            for k in range(N):
                k2 = (k + 1) % N
                A, B, C, D = j * N + k, j * N + k2, (j + 1) * N + k2, (j + 1) * N + k
                ua, ub = k / N * 8, (k + 1) / N * 8
                caras += [(A, B, C), (A, C, D)]
                uvs += [[(ua, j / 2), (ub, j / 2), (ub, (j + 1) / 2)], [(ua, j / 2), (ub, (j + 1) / 2), (ua, (j + 1) / 2)]]
        _agrega(malla, verts, caras, uvs, pesos_v, _mat_simple("vivo"))


def pon_lentes(p, arm, malla, ojos):
    """Anteojos a la medida de la cara: objeto rígido «lentes» colgado del hueso «cabeza» con
    dos materiales, «armazon» y «cristal». Se llama con la malla ya en su pose de reposo final.
    La web los muestra u oculta (y elige estilo: de vista o de sol) por persona."""
    me = malla.data
    nV = len(me.vertices)
    co = np.zeros(nV * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    if not len(ojos[0]) or not len(ojos[1]):
        return None
    cI, cD = co[ojos[0]].mean(0), co[ojos[1]].mean(0)       # ojo izquierdo (+X) y derecho
    ipd = abs(cI[0] - cD[0])
    xm, zc = (cI[0] + cD[0]) / 2, (cI[2] + cD[2]) / 2
    y_ojo = min(co[ojos[0]][:, 1].min(), co[ojos[1]][:, 1].min())
    nP = len(me.polygons)
    mi = np.zeros(nP, dtype=np.int32)
    me.polygons.foreach_get("material_index", mi)
    lv = np.zeros(nP * 3, dtype=np.int32)
    me.loops.foreach_get("vertex_index", lv)
    k_cab = [i for i, m in enumerate(me.materials) if m and m.name.split(".")[0] == "cabeza"]
    cab = co[np.unique(lv.reshape(nP, 3)[np.isin(mi, k_cab)])]
    x, y, z = cab[:, 0] - xm, cab[:, 1], cab[:, 2] - zc

    def mas_al_frente(sel, defecto):
        return float(y[sel].min()) if sel.any() else defecto
    y_puente = mas_al_frente((np.abs(x) < 0.012) & (np.abs(z) < 0.012), y_ojo - 0.008)
    y_ceja = mas_al_frente((np.abs(x) > 0.012) & (np.abs(x) < 0.05) & (z > 0.008) & (z < 0.024), y_ojo - 0.006)
    yl = min(y_ojo - 0.012, y_puente - 0.0012, y_ceja - 0.0005)
    sien = (z > -0.005) & (z < 0.02) & (y > y_ojo + 0.035) & (y < y_ojo + 0.10)
    x_sien = float(np.abs(x[sien]).max()) + 0.002 if sien.any() else ipd * 1.2
    esc = ipd / 0.063
    w = float(np.clip(ipd - 0.0135, 0.045, 0.055))
    h = w * 0.82
    a, b = w / 2, h / 2
    cxl = ipd / 2 + 0.0008
    czl = -0.0025
    N = 28
    grosor, fondo = 0.0019, 0.0030
    V, F, MI = [], [], []

    def cara4(q, m):
        k = len(V)
        V.extend(q)
        F.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
        MI.extend([m, m])

    def contorno(s, crece=0.0):
        """Contorno del cristal del lado s (+1 izquierdo, −1 derecho): lista de (x, z, y)."""
        pts = []
        for k in range(N):
            t = 2 * math.pi * k / N
            ct, st = math.cos(t), math.sin(t)
            ex = 2 / 2.7
            lx = (a + crece) * math.copysign(abs(ct) ** ex, ct)
            lz = (b + crece) * math.copysign(abs(st) ** ex, st)
            lx *= 1 - 0.10 * max(0.0, -lz / b)                 # más angosto abajo
            lz += 0.0016 * (lx / a)                            # la esquina de fuera, un poco más alta
            px = s * (cxl + lx)
            py = yl + math.tan(math.radians(6)) * max(0.0, cxl + lx - (cxl - a))   # curva envolvente
            pts.append((px, czl + lz, py))
        return pts
    for s in (1, -1):
        dentro, fuera = contorno(s, -0.0003), contorno(s, grosor)
        for k in range(N):
            k2 = (k + 1) % N
            if s < 0:
                k, k2 = k2, k
            (x0, z0, y0), (x1, z1, y1) = dentro[k], dentro[k2]
            (X0, Z0, Y0), (X1, Z1, Y1) = fuera[k], fuera[k2]
            f, t = -fondo / 2, fondo / 2
            cara4([(xm + X0, Y0 + f, zc + Z0), (xm + X1, Y1 + f, zc + Z1), (xm + x1, y1 + f, zc + z1), (xm + x0, y0 + f, zc + z0)], 0)   # frente
            cara4([(xm + X1, Y1 + t, zc + Z1), (xm + X0, Y0 + t, zc + Z0), (xm + x0, y0 + t, zc + z0), (xm + x1, y1 + t, zc + z1)], 0)   # atrás
            cara4([(xm + X0, Y0 + t, zc + Z0), (xm + X1, Y1 + t, zc + Z1), (xm + X1, Y1 + f, zc + Z1), (xm + X0, Y0 + f, zc + Z0)], 0)   # canto de fuera
            cara4([(xm + x1, y1 + t, zc + z1), (xm + x0, y0 + t, zc + z0), (xm + x0, y0 + f, zc + z0), (xm + x1, y1 + f, zc + z1)], 0)   # canto de dentro
        # cristal: abanico
        c = contorno(s, 0.0)
        ccx = sum(q[0] for q in c) / N
        ccz = sum(q[1] for q in c) / N
        ccy = sum(q[2] for q in c) / N
        k0 = len(V)
        V.append((xm + ccx, ccy, zc + ccz))
        V.extend([(xm + q[0], q[2], zc + q[1]) for q in c])
        for k in range(N):
            k2 = (k + 1) % N
            F.append((k0, k0 + 1 + k, k0 + 1 + k2) if s > 0 else (k0, k0 + 1 + k2, k0 + 1 + k))
            MI.append(1)

    def barra(pts, medio_ancho, medio_alto, lateral=Vector((1, 0, 0)), arriba=Vector((0, 0, 1))):
        """Barra de sección rectangular a lo largo de una línea de puntos (cada uno con su sección)."""
        anillos = []
        for q, ha, hz in zip(pts, medio_ancho, medio_alto):
            q = Vector(q)
            anillos.append([q - lateral * ha - arriba * hz, q + lateral * ha - arriba * hz,
                            q + lateral * ha + arriba * hz, q - lateral * ha + arriba * hz])
        for A, B in zip(anillos[:-1], anillos[1:]):
            for k in range(4):
                k2 = (k + 1) % 4
                cara4([A[k], A[k2], B[k2], B[k]], 0)
                cara4([A[k2], A[k], B[k], B[k2]], 0)          # las dos caras: no importa el giro
        cara4(anillos[0], 0)
        cara4(anillos[0][::-1], 0)
        cara4(anillos[-1], 0)
        cara4(anillos[-1][::-1], 0)
    # puente
    xi = cxl - a - 0.0004
    zp = zc + czl + b * 0.42
    barra([(xm - xi, yl, zp), (xm - xi * 0.45, yl - 0.0012, zp + 0.0016), (xm + xi * 0.45, yl - 0.0012, zp + 0.0016), (xm + xi, yl, zp)],
          [0.0015] * 4, [0.0015] * 4, lateral=Vector((0, 1, 0)))
    # patillas
    y_oreja = y_ojo + 0.092 * esc
    for s in (1, -1):
        xb = s * (cxl + a + grosor * 0.6)
        yb = yl + math.tan(math.radians(6)) * (2 * a)
        zb = zc + czl + b * 0.5
        xs = s * max(x_sien, abs(xb) + 0.004)
        barra([(xm + xb, yb, zb), (xm + xs, y_ojo + 0.045 * esc, zb - 0.001), (xm + xs, y_oreja, zb - 0.003),
               (xm + xs - s * 0.004, y_oreja + 0.022 * esc, zb - 0.022)],
              [0.0011, 0.0010, 0.0010, 0.0011], [0.0026, 0.0019, 0.0016, 0.0019])
    ml = bpy.data.meshes.new("lentes")
    ml.from_pydata([tuple(float(c) for c in v) for v in V], [], F)
    for nombre in ("armazon", "cristal"):
        ml.materials.append(bpy.data.materials.new(nombre))
    ml.polygons.foreach_set("material_index", MI)
    ml.polygons.foreach_set("use_smooth", [False] * len(F))
    ml.update()
    o = bpy.data.objects.new("lentes", ml)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    o.parent = arm
    o.parent_type = "BONE"
    o.parent_bone = "cabeza"
    bpy.context.view_layer.update()
    o.matrix_world = Matrix()
    bpy.context.view_layer.update()
    return o


# ───────────────────────────────── animación ─────────────────────────────────

def _prof(b):
    d = 0
    while b.parent:
        b = b.parent
        d += 1
    return d


def muestrea(ruta, cuadros_por_segundo_destino=None, n_destino=None):
    """Importa un clip de Rocketbox y devuelve por cuadro la rotación de mundo de cada
    hueso y la posición de la pelvis. n_destino: número de intervalos a remuestrear."""
    nuevos = importa_fbx(ruta)
    S = [o for o in nuevos if o.type == "ARMATURE"][0]
    sc = bpy.context.scene
    act = S.animation_data.action
    f0, f1 = [int(round(x)) for x in act.frame_range]
    n = n_destino or (f1 - f0)
    cuadros = []
    for i in range(n + 1):
        t = f0 + (f1 - f0) * i / n
        sc.frame_set(int(math.floor(t)), subframe=t - math.floor(t))
        mw = S.matrix_world.copy()
        cuadros.append(dict(
            R={pb.name: (mw @ pb.matrix).to_3x3().normalized() for pb in S.pose.bones},
            pelvis=(mw @ S.pose.bones["Bip01 Pelvis"].matrix).translation.copy()))
    pierna = S.data.bones["Bip01 L Thigh"].length + S.data.bones["Bip01 L Calf"].length
    pierna *= S.matrix_world.to_scale()[0]
    for o in nuevos:
        bpy.data.objects.remove(o)
    for a in list(bpy.data.actions):
        if a.name not in ("caminar", "quieto"):
            bpy.data.actions.remove(a)
    avance = cuadros[-1]["pelvis"] - cuadros[0]["pelvis"]
    return dict(cuadros=cuadros, pierna=pierna, avance=avance, duracion=(f1 - f0) / 30.0)


def rot_locales(arm, R, solo=None):
    """Rotaciones de pose (cuaterniones) que llevan cada hueso a la orientación de mundo R."""
    q = {}
    for b in arm.data.bones:
        if b.name not in R or (solo and not solo(b.name)):
            continue
        Ab = R[b.name]
        rest = b.matrix_local.to_3x3()
        if b.parent and b.parent.name in R:
            rel = b.parent.matrix_local.to_3x3().inverted() @ rest
            q[b.name] = (rel.inverted() @ (R[b.parent.name].inverted() @ Ab)).to_quaternion()
        else:
            q[b.name] = (rest.inverted() @ Ab).to_quaternion()
    return q


def hornea_dedos(arm, malla, W, nombres, R):
    """Curva los dedos como en el clip y deja esa pose como forma de reposo de la malla."""
    q = rot_locales(arm, R, solo=lambda n: "Finger" in n)
    for n, v in q.items():
        arm.pose.bones[n].rotation_quaternion = v
    bpy.context.view_layer.update()
    me = malla.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    co4 = np.concatenate([co, np.ones((len(co), 1))], 1)
    nuevo = np.zeros_like(co)
    for j, n in enumerate(nombres):
        w = W[:, j]
        if not w.any():
            continue
        if "Finger" in n:
            M = np.array(arm.pose.bones[n].matrix @ arm.data.bones[n].matrix_local.inverted())
            nuevo += w[:, None] * (co4 @ M.T)[:, :3]
        else:
            nuevo += w[:, None] * co
    me.vertices.foreach_set("co", nuevo.ravel())
    me.update()
    for n in q:
        arm.pose.bones[n].rotation_quaternion = Quaternion()
    bpy.context.view_layer.update()


def reduce_esqueleto(arm, malla, W, nombres):
    """Funde los huesos que no están en HUESOS en su ancestro conservado, limita a 4
    influencias, borra los huesos sobrantes y renombra al esqueleto común."""
    ind = {n: i for i, n in enumerate(nombres)}
    conserva = [n for n in nombres if n in HUESOS]
    W2 = np.zeros((W.shape[0], len(conserva)))
    for n in nombres:
        b = arm.data.bones[n]
        while b.name not in HUESOS:
            b = b.parent
        W2[:, conserva.index(b.name)] += W[:, ind[n]]
    # 4 influencias como máximo
    orden = np.argsort(-W2, 1)
    corte = np.take_along_axis(W2, orden[:, 3:4], 1)
    W2[W2 < corte] = 0
    W2[W2 < 0.01] = 0
    W2 /= W2.sum(1, keepdims=True)
    malla.vertex_groups.clear()
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    for b in list(eb):
        if b.name not in HUESOS:
            eb.remove(b)
    bpy.ops.object.mode_set(mode="OBJECT")
    for viejo, nuevo in HUESOS.items():
        arm.data.bones[viejo].name = nuevo
    for j, n in enumerate(conserva):
        g = malla.vertex_groups.new(name=HUESOS[n])
        for v in np.nonzero(W2[:, j] > 0)[0]:
            g.add([int(v)], float(W2[v, j]), "REPLACE")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    bpy.context.view_layer.update()
    return W2, [HUESOS[n] for n in conserva]


def reposo_de_referencia():
    """Orientación de reposo (mundo) de cada hueso del avatar de referencia (PERSONAS[0])."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm, _ = importa_avatar(PERSONAS[0])
    return {HUESOS[b.name]: b.matrix_local.to_3x3().copy() for b in arm.data.bones if b.name in HUESOS}


def reposo_canonico(arm, malla, W2, huesos, canon):
    """Lleva el esqueleto a la pose de reposo de referencia y la deja como reposo (malla y
    normales incluidas). Así las rotaciones de reposo son idénticas en todas las personas
    (los avatares de hombre y de mujer de Rocketbox difieren hasta 12°) y las pistas de
    rotación de un clip sirven para cualquiera. Devuelve el giro máximo aplicado (grados)."""
    q = rot_locales(arm, canon)
    giro = max(math.degrees(v.angle if v.angle < math.pi else 2 * math.pi - v.angle) for v in q.values())
    if giro < 0.01:
        return giro
    for n, v in q.items():
        arm.pose.bones[n].rotation_quaternion = v
    bpy.context.view_layer.update()
    me = malla.data
    nV = len(me.vertices)
    co = np.zeros(nV * 3)
    me.vertices.foreach_get("co", co)
    co4 = np.concatenate([co.reshape(-1, 3), np.ones((nV, 1))], 1)
    Mv = np.zeros((nV, 4, 4))
    for j, n in enumerate(huesos):
        M = np.array(arm.pose.bones[n].matrix @ arm.data.bones[n].matrix_local.inverted())
        Mv += W2[:, j, None, None] * M[None]
    nuevo = np.einsum("vij,vj->vi", Mv, co4)[:, :3]
    lv = np.zeros(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("vertex_index", lv)
    cn = np.zeros(len(me.loops) * 3, dtype=np.float32)
    me.corner_normals.foreach_get("vector", cn)
    cn = np.einsum("lij,lj->li", Mv[lv][:, :3, :3], cn.reshape(-1, 3))
    cn /= np.maximum(np.linalg.norm(cn, axis=1, keepdims=True), 1e-9)
    me.vertices.foreach_set("co", nuevo.ravel())
    me.update()
    me.normals_split_custom_set(cn.tolist())
    me.update()
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    return giro


def _z_minimo(malla):
    dg = bpy.context.evaluated_depsgraph_get()
    e = malla.evaluated_get(dg)
    m = e.to_mesh()
    z = np.zeros(len(m.vertices) * 3)
    m.vertices.foreach_get("co", z)
    e.to_mesh_clear()
    return float(z.reshape(-1, 3)[:, 2].min())


def crea_accion(arm, malla, nombre, clip, k, quita_avance):
    """Escribe la acción «nombre» en el esqueleto reducido a partir del clip muestreado."""
    cuadros = clip["cuadros"]
    n = len(cuadros) - 1
    inv = {v: kk for kk, v in HUESOS.items()}
    pel = arm.data.bones["pelvis"]
    Rp = pel.matrix_local.to_3x3().inverted()
    pos = np.array([c["pelvis"][:] for c in cuadros])
    if quita_avance:
        pos = pos - np.outer(np.arange(n + 1) / n, np.array(clip["avance"][:]))
    pos[:, :2] -= pos[:-1, :2].mean(0)
    pos *= k
    act = bpy.data.actions.new(nombre)
    arm.animation_data_create()
    arm.animation_data.action = act
    previo = {}
    poses = []
    for i, c in enumerate(cuadros):
        R = {HUESOS[a]: m for a, m in c["R"].items() if a in HUESOS}
        q = rot_locales(arm, R)
        for b, v in q.items():
            if b in previo and previo[b].dot(v) < 0:
                v = -v
            previo[b] = v
        poses.append(dict(q))
    poses[-1] = poses[0]
    pos[-1] = pos[0]
    # altura: mediana del punto más bajo de la malla a lo largo del clip → z = 0
    zs = []
    for i in range(n):
        for b, v in poses[i].items():
            arm.pose.bones[b].rotation_quaternion = v
        arm.pose.bones["pelvis"].location = Rp @ (Vector(pos[i]) - pel.head_local)
        bpy.context.view_layer.update()
        zs.append(_z_minimo(malla))
    pos[:, 2] -= float(np.median(zs))
    for i in range(n + 1):
        for b, v in poses[i].items():
            pb = arm.pose.bones[b]
            pb.rotation_quaternion = v
            pb.keyframe_insert("rotation_quaternion", frame=i)
        pb = arm.pose.bones["pelvis"]
        pb.location = Rp @ (Vector(pos[i]) - pel.head_local)
        pb.keyframe_insert("location", frame=i)
    act.use_fake_user = True
    return act, n


# ───────────────────────────────── GLB ─────────────────────────────────

# Qué texturas (de `fin`) lleva cada material: (color, normales, rugosidad+máscaras)
TEXTURAS_DE = {
    "cuerpo": ("cuerpo", "cuerpo_n", "cuerpo_mr"), "cabeza": ("cabeza", "cabeza_n", "cabeza_mr"),
    "pelo": ("pelo", None, None), "bordado": ("bordado", None, None),
    "camisa": ("cuerpo", "cuerpo_n", "cuerpo_mr"), "pantalon": ("cuerpo", "cuerpo_n", "cuerpo_mr"),
    "falda": ("cuerpo", "cuerpo_n", "cuerpo_mr"), "vestido": ("cuerpo", "cuerpo_n", "cuerpo_mr"),
}
# Materiales sin textura de Rocketbox: (color lineal RGBA, metal, rugosidad, modo alfa)
LISOS = {
    "placa": ((0.83, 0.62, 0.30, 1.0), 1.0, 0.34, None),
    "vivo": (None, 0.0, 0.7, None),
    "armazon": ((0.02, 0.018, 0.016, 1.0), 0.0, 0.28, None),
    "cristal": ((0.75, 0.85, 0.95, 0.22), 0.0, 0.04, "BLEND"),
}


def parchea_glb(ruta, colores, alfa, fin, lentes=None):
    """Deja el GLB como lo quiere la web: sus texturas definitivas (color en WebP, normales y
    rugosidad en JPEG 4:4:4), factor de color en las prendas, pelo con recorte alfa, bordado
    con mezcla alfa, sin pistas de escala ni de traslación (salvo la pelvis), el atributo
    _ZONA solo donde hace falta, los anteojos ocultos (escala 0) si la persona no los usa de
    fábrica y el binario compactado."""
    with open(ruta, "rb") as f:
        d = f.read()
    largo_json = struct.unpack_from("<I", d, 12)[0]
    js = json.loads(d[20:20 + largo_json])
    bin0 = d[20 + largo_json + 8:]
    # las imágenes que exportó Blender eran de relleno: fuera
    js["images"], js["textures"] = [], []
    js["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]
    usadas = []      # nombres de `fin` en el orden en que se usan

    def tex(nombre):
        if nombre is None or nombre not in fin:
            return None
        if nombre not in usadas:
            usadas.append(nombre)
        return {"index": usadas.index(nombre)}
    for m in js.get("materials", []):
        m.pop("extras", None)
        m.pop("normalTexture", None)
        nombre = m["name"] = m["name"].split(".")[0]
        pbr = m["pbrMetallicRoughness"] = {"metallicFactor": 0.0}
        color, normal, mr = TEXTURAS_DE.get(nombre, (None, None, None))
        t = tex(color)
        if t:
            pbr["baseColorTexture"] = t
        t = tex(normal)
        if t:
            m["normalTexture"] = t
        t = tex(mr)
        pbr["roughnessFactor"] = 1.0 if t else {"pelo": 0.55, "bordado": 0.6}.get(nombre, 0.75)
        if t:
            pbr["metallicRoughnessTexture"] = t
        if nombre in LISOS:
            c, metal, rug, modo = LISOS[nombre]
            pbr["metallicFactor"], pbr["roughnessFactor"] = metal, rug
            if c:
                pbr["baseColorFactor"] = list(c)
            if modo:
                m["alphaMode"] = modo
        if nombre in colores:
            pbr["baseColorFactor"] = [round(c, 4) for c in colores[nombre]] + [1.0]
        m["doubleSided"] = nombre in alfa or nombre == "cristal"
        m.pop("alphaCutoff", None)
        if nombre in alfa:
            m["alphaMode"] = "MASK"
            m["alphaCutoff"] = 0.4
        elif nombre == "bordado":
            m["alphaMode"] = "BLEND"
        elif nombre not in LISOS or not LISOS[nombre][3]:
            m.pop("alphaMode", None)
    nombres_mat = [m["name"] for m in js.get("materials", [])]
    for me in js.get("meshes", []):          # _ZONA solo en piel y cabeza; TEXCOORD fuera donde no hay textura
        for pr in me["primitives"]:
            nm = nombres_mat[pr["material"]] if "material" in pr else ""
            if nm not in ("cuerpo", "cabeza"):
                pr["attributes"].pop("_ZONA", None)
            if nm in ("armazon", "cristal"):
                pr["attributes"].pop("TEXCOORD_0", None)
    nodos = js["nodes"]
    for nd in nodos:
        if nd.get("name") == "lentes" and not lentes:
            nd["scale"] = [0.0, 0.0, 0.0]
    for a in js.get("animations", []):
        ch = []
        for c in a["channels"]:
            camino = c["target"]["path"]
            nom = nodos[c["target"]["node"]].get("name", "")
            if camino == "scale" or (camino == "translation" and nom != "pelvis"):
                continue
            ch.append(c)
        usados = sorted(set(c["sampler"] for c in ch))
        mapa = {s: i for i, s in enumerate(usados)}
        a["samplers"] = [a["samplers"][s] for s in usados]
        for c in ch:
            c["sampler"] = mapa[c["sampler"]]
        a["channels"] = ch
    # compacta: solo accesores y vistas en uso
    acc_usados = set()
    for me in js.get("meshes", []):
        for pr in me["primitives"]:
            acc_usados.update(pr["attributes"].values())
            if "indices" in pr:
                acc_usados.add(pr["indices"])
    for s in js.get("skins", []):
        if "inverseBindMatrices" in s:
            acc_usados.add(s["inverseBindMatrices"])
    for a in js.get("animations", []):
        for s in a["samplers"]:
            acc_usados.update((s["input"], s["output"]))
    acc_orden = sorted(acc_usados)
    acc_mapa = {a: i for i, a in enumerate(acc_orden)}
    vistas_usadas = set(js["accessors"][a]["bufferView"] for a in acc_orden)
    v_orden = sorted(vistas_usadas)
    v_mapa = {v: i for i, v in enumerate(v_orden)}
    nuevo = bytearray()
    vistas = []
    for v in v_orden:
        bv = dict(js["bufferViews"][v])
        ini = bv.get("byteOffset", 0)
        while len(nuevo) % 4:
            nuevo.append(0)
        bv["byteOffset"] = len(nuevo)
        nuevo += bin0[ini:ini + bv["byteLength"]]
        vistas.append(bv)
    while len(nuevo) % 4:
        nuevo.append(0)
    js["bufferViews"] = vistas
    accs = []
    for a in acc_orden:
        ac = dict(js["accessors"][a])
        ac["bufferView"] = v_mapa[ac["bufferView"]]
        accs.append(ac)
    js["accessors"] = accs
    for me in js.get("meshes", []):
        me.pop("extras", None)
        for pr in me["primitives"]:
            pr["attributes"] = {k: acc_mapa[v] for k, v in pr["attributes"].items()}
            if "indices" in pr:
                pr["indices"] = acc_mapa[pr["indices"]]
    for s in js.get("skins", []):
        if "inverseBindMatrices" in s:
            s["inverseBindMatrices"] = acc_mapa[s["inverseBindMatrices"]]
    for a in js.get("animations", []):
        for s in a["samplers"]:
            s["input"], s["output"] = acc_mapa[s["input"]], acc_mapa[s["output"]]
    for nd in nodos:
        nd.pop("extras", None)
        if nd.get("name") == "lentes":       # de fábrica: 'vista' | 'sol' | '' (la web lo lee en userData)
            nd["extras"] = {"lentes": lentes or ""}
    hay_webp = False
    for nombre in usadas:                    # incrusta las texturas definitivas
        archivo, mime = fin[nombre]
        with open(archivo, "rb") as f:
            datos_img = f.read()
        while len(nuevo) % 4:
            nuevo.append(0)
        js["bufferViews"].append({"buffer": 0, "byteOffset": len(nuevo), "byteLength": len(datos_img)})
        nuevo += datos_img
        js["images"].append({"bufferView": len(js["bufferViews"]) - 1, "mimeType": mime, "name": nombre})
        if mime == "image/webp":
            hay_webp = True
            js["textures"].append({"sampler": 0, "name": nombre, "extensions": {"EXT_texture_webp": {"source": len(js["images"]) - 1}}})
        else:
            js["textures"].append({"sampler": 0, "name": nombre, "source": len(js["images"]) - 1})
    while len(nuevo) % 4:
        nuevo.append(0)
    for clave in ("extensionsUsed", "extensionsRequired"):
        ext = [e for e in js.get(clave, []) if e != "EXT_texture_webp"] + (["EXT_texture_webp"] if hay_webp else [])
        if ext:
            js[clave] = ext
        else:
            js.pop(clave, None)
    js["buffers"] = [{"byteLength": len(nuevo)}]
    js["asset"]["generator"] = "Isla La Encantada · gente.py (Blender %s)" % bpy.app.version_string
    js["asset"]["copyright"] = "Mallas, texturas y animación: Microsoft Rocketbox Avatar Library, (c) 2020 Microsoft, licencia MIT"
    txt = json.dumps(js, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    while len(txt) % 4:
        txt += b" "
    total = 12 + 8 + len(txt) + 8 + len(nuevo)
    with open(ruta, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, total))
        f.write(struct.pack("<II", len(txt), 0x4E4F534A))
        f.write(txt)
        f.write(struct.pack("<II", len(nuevo), 0x004E4942))
        f.write(nuevo)
    return js


def construye(p, canon, depura=False):
    """Construye el GLB de una persona. Devuelve su ficha para gente.json."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    arm, malla = importa_avatar(p)
    if p.get("quita"):
        quita_materiales(malla, p["quita"])
    triangula(malla.data)
    if p.get("quita_uv"):
        quita_caras_uv(malla, p["quita_uv"])
    embellece(p, arm, malla)
    if p.get("uniforme"):
        pon_insignias(p, arm, malla)
    W, nombres = pesos(malla, arm)  # antes de reconstruir la malla (se pierden los grupos)
    endereza_caras(malla)
    clase, datos = segmenta(p, malla, W, nombres)
    rutas, fin = texturas(p, clase, datos, depura)
    if p.get("uniforme"):
        fin["bordado"] = textura_bordado(os.path.join(TMP, "bordado.png"))
    ojos = marca_zonas(malla, W, nombres, datos)
    materiales = viste(p, malla, clase, datos, rutas, depura)
    # clips (el de caminar se remuestrea para que el paso corresponda a VELOCIDAD)
    pierna = arm.data.bones["Bip01 L Thigh"].length + arm.data.bones["Bip01 L Calf"].length
    crudo = muestrea(os.path.join(ROCKETBOX, CLIPS[p["sexo"]]["caminar"]))
    k = pierna / crudo["pierna"]
    zancada = abs(crudo["avance"].y) * k
    n_cam = int(round(zancada / VELOCIDAD * FPS))
    cam = muestrea(os.path.join(ROCKETBOX, CLIPS[p["sexo"]]["caminar"]), n_destino=n_cam)
    qui = muestrea(os.path.join(ROCKETBOX, CLIPS[p["sexo"]]["quieto"]))
    hornea_dedos(arm, malla, W, nombres, cam["cuadros"][0]["R"])
    W2, huesos = reduce_esqueleto(arm, malla, W, nombres)
    giro = reposo_canonico(arm, malla, W2, huesos, canon)
    lentes = pon_lentes(p, arm, malla, ojos)
    a_q, n_q = crea_accion(arm, malla, "quieto", qui, k, False)
    a_c, n_c = crea_accion(arm, malla, "caminar", cam, k, True)
    # pose de reposo limpia para exportar
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    me = malla.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    altura = float(co[:, 2].max() - min(co[:, 2].min(), 0))
    arm.name = "persona"
    arm.data.name = "esqueleto"
    malla.name = "cuerpo"
    me.name = "cuerpo"
    os.makedirs(SALIDA, exist_ok=True)
    ruta = os.path.join(SALIDA, p["id"] + ".glb")
    for o in bpy.data.objects:
        o.select_set(o in (arm, malla, lentes))
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(
        filepath=ruta, export_format="GLB", use_selection=True, export_yup=True,
        export_apply=False, export_skins=True, export_all_influences=False, export_influence_nb=4,
        export_morph=False, export_cameras=False, export_lights=False, export_extras=False,
        export_materials="EXPORT", export_image_format="AUTO", export_tangents=False,
        export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True,
        export_frame_range=False, export_anim_single_armature=True, export_bake_animation=False,
        export_optimize_animation_size=False, export_def_bones=False,
        export_attributes=True, export_draco_mesh_compression_enable=False)
    colores = {n: hexa_lineal(COLORES_DEPURA[n] if depura else p["colores"][n])
               for n in materiales if n in p["colores"]}
    for n in ("bordado", "vivo"):
        if n in materiales:
            colores[n] = hexa_lineal(p["colores"].get("vivo", "bronce"))
    alfa = [n for n in materiales if n == "pelo"]
    js = parchea_glb(ruta, colores, alfa, fin, lentes=p.get("lentes"))
    tris = len(me.polygons)
    ficha = dict(
        id=p["id"], archivo=p["id"] + ".glb", sexo=p["sexo"], rol=p["rol"], altura=round(altura, 3),
        descripcion=p["nota"], materiales=materiales,
        tintables={n: hexa(p["colores"][n]) for n in materiales if n in p["colores"] and n not in PIEZAS},
        prenda="vestido" if p["sup"] == p["inf"] else p["sup"] + "+" + p["inf"],
        uniforme=bool(p.get("uniforme")), vivo=hexa(p["colores"]["vivo"]) if "vivo" in p["colores"] else None,
        piezas=[n for n in materiales if n in PIEZAS] + (["lentes"] if lentes else []),
        lentes=p.get("lentes"), barba=bool(p.get("barba") or p.get("barba3")), tela=p.get("tela") or {},
        alfa=alfa, triangulos=tris + (len(lentes.data.polygons) if lentes else 0), huesos=len(huesos),
        clips={"caminar": round(n_c / FPS, 4), "quieto": round(n_q / FPS, 4)},
        velocidad=round(zancada / (n_c / FPS), 3), zancada=round(zancada, 3),
        fuente="Microsoft-Rocketbox/Assets/Avatars/" + p["fuente"],
        kb=round(os.path.getsize(ruta) / 1024))
    print("✓ %s  %s  %d tris  %d kB  %.2f m  caminar %.2fs @ %.2f m/s  reposo corregido %.1f°  clips GLB: %s" % (
        p["id"], p["fuente"], tris, ficha["kb"], altura, n_c / FPS, ficha["velocidad"], giro,
        [a["name"] for a in js.get("animations", [])]))
    return ficha, huesos


# ───────────────────────────────── verificación ─────────────────────────────────

LEJOS = 200.0  # separación entre filas de una hoja (cada fila se renderiza aparte)
PICADO = math.radians(7)  # la cámara mira un poco hacia abajo para ver el piso y las sombras


def _apunta(cam, cx, z=0.93):
    cam.rotation_euler = (math.pi / 2 - PICADO, 0, 0)
    cam.location = (cx, -30 * math.cos(PICADO), z + 30 * math.sin(PICADO))


def _escena_estudio(ancho, alto, muestras=32):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = muestras
    sc.cycles.use_denoising = True
    sc.cycles.transparent_max_bounces = 64  # muchas tarjetas de pelo encimadas: con 8 salen negras
    sc.render.resolution_x, sc.render.resolution_y = ancho, alto
    sc.render.fps = FPS
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("cielo")
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    fondo = [n for n in w.node_tree.nodes if n.type == "BACKGROUND"][0]
    fondo.inputs[0].default_value = (0.62, 0.74, 0.95, 1)
    fondo.inputs[1].default_value = 0.9
    sol = bpy.data.objects.new("sol", bpy.data.lights.new("sol", "SUN"))
    sc.collection.objects.link(sol)
    sol.data.energy = 3.2
    sol.data.angle = math.radians(3)
    sol.rotation_euler = (math.radians(52), 0, math.radians(-35))
    me = bpy.data.meshes.new("piso")
    me.from_pydata([(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [], [(0, 1, 2, 3)])
    piso = bpy.data.objects.new("piso", me)
    sc.collection.objects.link(piso)
    m = bpy.data.materials.new("piso")
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]
    b.inputs["Base Color"].default_value = (0.5, 0.5, 0.5, 1)
    b.inputs["Roughness"].default_value = 0.9
    me.materials.append(m)
    cam = bpy.data.objects.new("camara", bpy.data.cameras.new("camara"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def _posa_glb(ruta, clip, fraccion, x, giro=0.0):
    """Importa un GLB, lo posa en «clip» a la fracción dada del ciclo y deja en la escena
    una copia estática de la malla en (x, y). Devuelve info de la importación."""
    sc = bpy.context.scene
    antes = set(o.name for o in bpy.data.objects)
    acc_antes = set(a.name for a in bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=ruta, disable_bone_shape=True)
    nuevos = [o for o in bpy.data.objects if o.name not in antes]
    arm = [o for o in nuevos if o.type == "ARMATURE"][0]
    mallas = [o for o in nuevos if o.type == "MESH" and o.parent == arm]
    acciones = [a for a in bpy.data.actions if a.name not in acc_antes]
    act = [a for a in acciones if a.name.split(".")[0].split("_")[0] == clip][0]
    arm.animation_data_create()
    arm.animation_data.action = act
    try:
        if arm.animation_data.action_slot is None and act.slots:
            arm.animation_data.action_slot = act.slots[0]
    except Exception:
        pass
    f0, f1 = act.frame_range
    t = f0 + (f1 - f0) * fraccion
    sc.frame_set(int(math.floor(t)), subframe=t - math.floor(t))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    copias = []
    for mo in mallas:
        me = bpy.data.meshes.new_from_object(mo.evaluated_get(dg))
        me.transform(mo.matrix_world)
        o = bpy.data.objects.new("copia", me)
        sc.collection.objects.link(o)
        o.location = (x, 0, 0)
        o.rotation_euler = (0, 0, giro)
        copias.append(o)
    info = dict(acciones=sorted(a.name for a in acciones), huesos=len(arm.data.bones),
                rango=(f0, f1), mallas=len(mallas))
    for o in nuevos:
        bpy.data.objects.remove(o)
    for a in acciones:
        bpy.data.actions.remove(a)
    return info, copias


def hoja_contacto(fichas, ruta_png, atras=False):
    """Todas las personas lado a lado, a media zancada, con luz de día neutra."""
    sc, cam = _escena_estudio(1600, 900)
    n = len(fichas)
    filas = 2 if n > 7 else 1
    por_fila = (n + filas - 1) // filas
    paso = 1.0
    for i, f in enumerate(fichas):
        fila, col = divmod(i, por_fila)
        x = (col - (por_fila - 1) / 2) * paso
        # dos filas: la de atrás se coloca arriba en la imagen con una segunda cámara virtual
        _posa_glb(os.path.join(SALIDA, f["archivo"]), "caminar", 0.12 + 0.5 * (i % 2), x + fila * LEJOS,
                  giro=math.radians((18 if i % 2 else -18) + (180 if atras else 0)))
    cam.data.type = "ORTHO"
    alto_fila = 2.05
    cam.data.ortho_scale = max(por_fila * paso + 0.3, alto_fila * filas * 1600 / 900)
    if filas == 1:
        _apunta(cam, 0)
        sc.render.filepath = ruta_png
        bpy.ops.render.render(write_still=True)
        return
    partes = []
    sc.render.resolution_y = 450
    cam.data.ortho_scale = max(por_fila * paso + 0.3, alto_fila * 1600 / 450)
    for fila in range(filas):
        _apunta(cam, fila * LEJOS)
        sc.render.filepath = os.path.join(TMP, "hoja_fila%d.png" % fila)
        bpy.ops.render.render(write_still=True)
        partes.append(Image.open(sc.render.filepath).convert("RGB"))
    hoja = Image.new("RGB", (1600, 450 * filas))
    for i, im in enumerate(partes):
        hoja.paste(im, (0, 450 * i))
    d = ImageDraw.Draw(hoja)
    for i, f in enumerate(fichas):
        fila, col = divmod(i, por_fila)
        x = 800 + (col - (por_fila - 1) / 2) * paso / cam.data.ortho_scale * 1600
        d.text((x - 30, 450 * fila + 6), "%s %s %s" % (f["archivo"][:-4], f["sexo"], f["rol"]), fill=(20, 20, 20))
    hoja.save(ruta_png)


def hoja_ciclo(ficha, ruta_png):
    """Cuatro cuadros del ciclo de caminata de una persona: de lado (arriba) y de frente."""
    sc, cam = _escena_estudio(1600, 900)
    sc.render.resolution_y = 450
    ruta = os.path.join(SALIDA, ficha["archivo"])
    for i, fr in enumerate((0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875)):
        _posa_glb(ruta, "caminar", fr, (i - 3.5) * 0.9, giro=math.radians(90))
        _posa_glb(ruta, "caminar", fr, (i - 3.5) * 0.9 + LEJOS, giro=0.0)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 2.05 * 1600 / 450
    partes = []
    for fila in range(2):
        _apunta(cam, fila * LEJOS)
        sc.render.filepath = os.path.join(TMP, "ciclo_fila%d.png" % fila)
        bpy.ops.render.render(write_still=True)
        partes.append(Image.open(sc.render.filepath).convert("RGB"))
    hoja = Image.new("RGB", (1600, 900))
    hoja.paste(partes[0], (0, 0))
    hoja.paste(partes[1], (0, 450))
    hoja.save(ruta_png)


def valida(ficha):
    """Reimporta un GLB en una escena limpia y comprueba esqueleto, pesos y animaciones."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    ruta = os.path.join(SALIDA, ficha["archivo"])
    bpy.ops.import_scene.gltf(filepath=ruta, disable_bone_shape=True)
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    mallas = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == arm and o.parent_type != "BONE"]
    assert len(bpy.data.actions) == 2, [a.name for a in bpy.data.actions]
    acciones = {a.name: a for a in bpy.data.actions}
    assert "caminar" in acciones and "quieto" in acciones, sorted(acciones)
    assert len(arm.data.bones) == len(HUESOS), len(arm.data.bones)
    assert set(b.name for b in arm.data.bones) == set(HUESOS.values())
    for mo in mallas:
        assert any(m.type == "ARMATURE" and m.object == arm for m in mo.modifiers), "sin modificador de armadura"
        sin = sum(1 for v in mo.data.vertices if not v.groups)
        assert sin == 0, "%d vértices sin pesos" % sin
        assert max(len(v.groups) for v in mo.data.vertices) <= 4

    def forma(act, fr):
        arm.animation_data_create()
        arm.animation_data.action = act
        try:
            if arm.animation_data.action_slot is None and act.slots:
                arm.animation_data.action_slot = act.slots[0]
        except Exception:
            pass
        f0, f1 = act.frame_range
        t = f0 + (f1 - f0) * fr
        sc.frame_set(int(math.floor(t)), subframe=t - math.floor(t))
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        cs = []
        for mo in mallas:
            e = mo.evaluated_get(dg)
            m = e.to_mesh()
            c = np.array([(e.matrix_world @ v.co)[:] for v in m.vertices])
            e.to_mesh_clear()
            cs.append(c)
        return np.concatenate(cs)
    res = {}
    for nombre in ("caminar", "quieto"):
        a = acciones[nombre]
        c0, c25, c50, c1 = (forma(a, x) for x in (0.0, 0.25, 0.5, 1.0))
        res[nombre] = dict(
            duracion=round((a.frame_range[1] - a.frame_range[0]) / FPS, 3),
            cierre_mm=round(float(np.abs(c0 - c1).max()) * 1000, 3),
            movimiento_m=round(float(np.abs(c0 - c50).max()), 3),
            ancho_m=round(float(c25[:, 0].max() - c25[:, 0].min()), 3),
            alto_m=round(float(c25[:, 2].max()), 3),
            piso_m=round(float(min(c0[:, 2].min(), c25[:, 2].min(), c50[:, 2].min())), 3),
            centro_xy=[round(float(x), 3) for x in c25[:, :2].mean(0)])
        assert np.isfinite(c25).all()
        assert res[nombre]["cierre_mm"] < 1.0, "el ciclo no cierra"
    # deslizamiento: mientras un pie apoya, debe ir hacia atrás a la velocidad de avance
    a = acciones["caminar"]
    forma(a, 0.0)
    f0, f1 = a.frame_range
    n = int(round(f1 - f0))
    pos = []
    for i in range(n + 1):
        sc.frame_set(int(f0) + i)
        bpy.context.view_layer.update()
        pos.append([(arm.matrix_world @ arm.pose.bones[h].head)[:] for h in ("pie_i", "pie_d")])
    pos = np.array(pos)  # (cuadros, 2 pies, xyz); el personaje mira a −Y
    vel = (pos[1:, :, 1] - pos[:-1, :, 1]) * FPS
    alt = (pos[1:, :, 2] + pos[:-1, :, 2]) / 2
    apoyo = alt < alt.min(0) + 0.012
    v_apoyo = float(vel[apoyo].mean())
    res["caminar"]["velocidad_pie_apoyado"] = round(v_apoyo, 3)
    res["caminar"]["velocidad_declarada"] = ficha["velocidad"]
    res["caminar"]["zancada_m"] = ficha["zancada"]
    assert abs(v_apoyo - ficha["velocidad"]) < 0.25, "los pies patinan: %.2f m/s" % v_apoyo
    assert res["caminar"]["movimiento_m"] > 0.15, "la caminata no mueve la malla"
    assert res["caminar"]["ancho_m"] < 0.9, "brazos en T durante la caminata"
    print("✓ validación de", ficha["archivo"], json.dumps(res, ensure_ascii=False))
    return res


# ───────────────────────────────── textos ─────────────────────────────────

def escribe_json(fichas, huesos):
    tint = []
    for f in fichas:
        for n in f["tintables"]:
            if n not in tint:
                tint.append(n)
    doc = dict(
        nota="Generado por herramientas/estudio/gente.py — no editar a mano.",
        velocidad=VELOCIDAD, fps=FPS, clips=["caminar", "quieto"],
        frente="+Z (glTF)", unidades="metros", huesos=huesos,
        tintables=tint, alfa=["pelo"],
        paleta=PALETA, marca=MARCA, molde="web/mundo/js/molde_gente.js",
        materiales_del_molde={
            "cuerpo": "piel y calzado (color, normales, rugosidad en G; atributo _ZONA)",
            "cabeza": "cara (color, normales, G = rugosidad, R = máscara de pelo pintado; atributo _ZONA)",
            "pelo": "tarjetas de pelo, alfa recortada, doble cara",
            "camisa|pantalon|falda|vestido": "prendas tintables (material.color)",
            "vivo": "cinturón del vestido de uniforme: segundo tono, tintable",
            "bordado": "parche del pecho con «%s»; su color es el tono vivo" % MARCA,
            "placa": "placa del nombre, UV 0–1 en su frente (molde_gente.ponNombre dibuja el texto)",
            "armazon|cristal": "anteojos (nodo «lentes», hijo del hueso cabeza; escala 0 = ocultos)"},
        uniformes={
            "recepcion": {"prenda": "#efe9dc", "abajo": "#2b3a55", "vivo": "#a8834a"},
            "mayordomia": {"prenda": "#f3f0e8", "abajo": "#26262b", "vivo": "#b08d57"},
            "villas": {"prenda": "#f3f0e8", "abajo": "#26262b", "vivo": "#b08d57"},
            "pisos": {"prenda": "#e9e2d2", "abajo": "#4a4338", "vivo": "#8c6a3c"},
            "comedor": {"prenda": "#efe9dc", "abajo": "#26262b", "vivo": "#7a2e2a"},
            "cocina": {"prenda": "#f6f4ee", "abajo": "#3a3d42", "vivo": "#3a3d42"},
            "bar": {"prenda": "#2c2f36", "abajo": "#26262b", "vivo": "#b08d57"},
            "spa": {"prenda": "#dfe6dc", "abajo": "#e6dcc8", "vivo": "#6f8f7a"},
            "jardin": {"prenda": "#5f7359", "abajo": "#4a4338", "vivo": "#d2bc98"},
            "mantenimiento": {"prenda": "#7d8791", "abajo": "#2b3a55", "vivo": "#d2bc98"},
            "seguridad": {"prenda": "#2b3a55", "abajo": "#20242c", "vivo": "#c9ccd1"},
            "nautico": {"prenda": "#f3f0e8", "abajo": "#2b3a55", "vivo": "#2f5f6c"},
            "playa": {"prenda": "#f3f0e8", "abajo": "#d2bc98", "vivo": "#2f5f6c"},
            "salud": {"prenda": "#f6f4ee", "abajo": "#e6dcc8", "vivo": "#4f8a8b"}},
        ayuda=("Cada prenda tintable usa la textura del cuerpo en gris claro y pone el color con "
               "material.color (baseColorFactor): para variar, clona el material y cambia .color. "
               "«pelo» va con alphaTest 0.4 y doble cara; «cuerpo» (piel y calzado) y «cabeza» no se tiñen. "
               "El aspecto fino (piel, ojos, pelo, tela, bordado, placa, anteojos) lo pone molde_gente.js: "
               "preparaModelo(gltf, ficha) una vez por GLB y vistePersona(obj, {ficha, camisa, abajo, vivo, "
               "nombre, lentes, talla}) por persona. rol = huesped | staff; el personal (uniforme: true) lleva "
               "bordado y placa; ellas, «vestido» (una sola prenda) y ellos, «camisa+pantalon». "
               "«caminar» está en el sitio: avanza al personaje a `velocidad` m/s por timeScale. "
                 "Todas las personas comparten huesos y pose de reposo: un clip sirve para cualquiera "
                 "(entre mujer y hombre el piso se desplaza ±3 cm por la pista pelvis.position)."),
        personas=fichas)
    with open(os.path.join(SALIDA, "gente.json"), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")


def escribe_creditos(fichas, commit):
    L = ["# RLR · Isla La Encantada — Ricardo López Reyero",
         "",
         "# Créditos y licencias de `web/mundo/modelos/gente/`",
         "",
         "Todos los personajes (`p01.glb` … `p%02d.glb`) se generan con `herramientas/estudio/gente.py`" % len(fichas),
         "a partir de **un solo origen**:",
         "",
         "**Microsoft Rocketbox Avatar Library** — <https://github.com/microsoft/Microsoft-Rocketbox>",
         "(commit `%s`). Copyright (c) 2020 Microsoft. **Licencia MIT.**" % commit,
         "",
         "De ahí salen las mallas, los esqueletos, las texturas y la captura de movimiento. Aquí se",
         "redistribuyen modificados: escala a metros, esqueleto reducido a 22 huesos renombrados, dedos",
         "horneados, texturas reducidas a 1024 px (color) y 512 px (normales y rugosidad, derivada del",
         "mapa especular), ropa pasada a gris para poder teñirla, variantes de tez y de color de pelo,",
         "gorras retiradas, retoque de rostro y figura (malla), piel emparejada, maquillaje, cejas y",
         "barba pintados sobre la textura, y clips remuestreados (caminata en el sitio a %.1f m/s)." % VELOCIDAD,
         "",
         "Hechos aquí por código (no vienen de terceros): el parche bordado «%s», la placa del" % MARCA,
         "nombre, el cinturón del uniforme y los anteojos. El bordado es un dibujo rasterizado con las",
         "tipografías **Caladea** (SIL OFL 1.1) e **Inter** (SIL OFL 1.1); no se redistribuyen las fuentes.",
         "",
         "| Archivo | Avatar de origen | Licencia |",
         "|---|---|---|"]
    for f in fichas:
        L.append("| `%s` (%s) | `%s` | MIT |" % (f["archivo"], "personal" if f["rol"] == "staff" else "huésped",
                                               f["fuente"].replace("Microsoft-Rocketbox/", "")))
    L += ["",
          "| Clip | Archivo de origen (`Assets/Animations/…`) | Licencia |",
          "|---|---|---|"]
    for sexo, d in CLIPS.items():
        for nombre, r in d.items():
            L.append("| `%s` (%s) | `%s` | MIT |" % (nombre, "mujeres" if sexo == "f" else "hombres", r.replace(ANIM, "")))
    L += ["",
          "No se usa ningún otro recurso de terceros (ni Mixamo, ni MakeHuman, ni Ready Player Me).",
          "",
          "Cita sugerida por los autores: M. Gonzalez-Franco et al., «The Rocketbox library and the utility",
          "of freely available rigged avatars», *Frontiers in Virtual Reality*, 2020,",
          "doi:10.3389/frvir.2020.561558.",
          "",
          "## Texto de la licencia (debe acompañar a las copias)",
          "",
          "```"]
    with open(os.path.join(ROCKETBOX, "LICENSE.md"), encoding="utf-8") as f:
        L += [x.rstrip() for x in f.read().strip().splitlines()]
    L += ["```", ""]
    with open(os.path.join(SALIDA, "CREDITOS.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L))


def main():
    args = sys.argv[1:]
    solo = None
    if "--solo" in args:
        solo = args[args.index("--solo") + 1].split(",")
    depura = "--depura" in args
    if depura:  # los GLB de depuración no pisan los buenos
        global SALIDA
        SALIDA = os.path.join(TMP, "depura")
    personas = [p for p in PERSONAS if not solo or p["id"] in solo]
    os.makedirs(TMP, exist_ok=True)
    if "--sin-descarga" in args:
        commit = _git("rev-parse", "HEAD", cwd=ROCKETBOX).strip()
    else:
        commit = descarga(personas)
    if commit != REPO_COMMIT:
        print("! aviso: Rocketbox está en %s; se verificó con %s" % (commit, REPO_COMMIT))
    fichas, huesos = [], []
    canon = reposo_de_referencia()
    for p in personas:
        ficha, huesos = construye(p, canon, depura)
        fichas.append(ficha)
    if not solo and not depura:
        escribe_json(fichas, huesos)
        escribe_creditos(fichas, commit)
    if "--sin-hojas" not in args:
        suf = "_" + "_".join(solo) if solo else ""
        suf += "_depura" if depura else ""
        hoja_contacto(fichas, os.path.join(BORRADOR, "gente_hoja%s.png" % suf))
        hoja_ciclo(fichas[0], os.path.join(BORRADOR, "gente_ciclo%s.png" % suf))
        if depura:
            hoja_contacto(fichas, os.path.join(BORRADOR, "gente_hoja%s_atras.png" % suf), atras=True)
    for f in fichas:
        valida(f)
    print("listo:", SALIDA)


if __name__ == "__main__":
    main()
