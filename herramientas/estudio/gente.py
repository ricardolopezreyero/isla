# RLR · Isla La Encantada — Ricardo López Reyero
# Fábrica de gente: arma la biblioteca de huéspedes y personal del resort como GLB con
# esqueleto y ciclos de caminata, listos para three.js (web/mundo/modelos/gente/).
#
# CÓMO SE CORRE (Blender como módulo de Python, sin interfaz):
#   /tmp/claude-0/s/014417598179/scratchpad/bl/bin/python herramientas/estudio/gente.py
#       → descarga lo que falte, construye todos los GLB, gente.json, CREDITOS.md,
#         las dos hojas de verificación (<borrador>/gente_hoja.png y gente_ciclo.png) y
#         valida cada GLB reimportándolo en una escena limpia (clips, huesos, pesos,
#         cierre del ciclo y que los pies no patinen). Tarda ~25 min con un núcleo libre.
#   Opciones:
#     --a-la-vez 4       cada persona en su proceso, cuatro a la vez (~9 min con cuatro núcleos). Es lo normal.
#     --solo p01,p07     construye solo esas personas (no reescribe gente.json); con --a-la-vez, sí lo actualiza
#     --junta            vuelve a escribir gente.json y CREDITOS.md con las fichas ya hechas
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
#       all_animations_max_motextr_static/{f,m}_idle_breathe_02.max.fbx (10 s)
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
#      El reposo se recompone (relaja): peso en una pierna, hombros caídos, codos y manos sueltos; los
#      pies no se mueven del piso (cinemática inversa de dos huesos).
#   5. Exporta GLB (sin Draco) con sus texturas embebidas: color a 1024 px en WebP
#      (EXT_texture_webp), normales y rugosidad a 512 px en JPEG 4:4:4.
#
# COSTURA (compone): los avatares de un mismo sexo comparten esqueleto, malla base de la cabeza y desplegado
# UV, así que cada persona se arma con piezas de varios: `fuente` (cara y pelo), `arriba`, `abajo` y `pies`.
#   · El cuello se une por UV y se lleva a un solo tono; escotes y tirantes se recortan sobre la línea pintada
#     (corta_fino); pantalones planchados y rectos (plancha); faldas largas y vestidos a media pierna hechos
#     aquí con caída y pliegues (falda), que siguen el paso y las poses sentadas. Nada de botas pintadas de piel.
#   · La tela se aplana (`plano`): fuera costuras, bolsas y estampados; la arruga de lino la pone el molde.
#   · La ropa se entalla (entalla): se mide contra el cuerpo base y sólo conserva parte de lo que le sobra. Orillas y
#     costuras llevan dobladillo, puntada y relieve sacados de la propia malla (_pespuntes).
#   · Al final (acaba): sombra propia horneada por vértice, normales y dirección de mechón del pelo, y fuera las
#     caras que nunca se ven (quita_ocultas).
#
# EL MOLDE (lo que da el realismo; lo demás lo hace al vuelo web/mundo/js/gente/molde_gente.js):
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
#     de tres días (barba3), tela limpia. La receta completa
#     está en docs/14-habitantes-y-charla.md, sección «Molde».
#   · Gestos: de <avatar>_facial.fbx (claves ARKit) salen la cara de reposo con media sonrisa (EXPRESION) y seis
#     morph targets dispersos (GESTOS + mirada); los mueve molde_gente.js.
#   · Anteojos a la medida de cada cara: objeto rígido «lentes» (materiales «armazon» y «cristal»)
#     colgado del hueso «cabeza»; sale oculto (escala 0) salvo en quien los trae de fábrica.
#   · Variantes: «tono» (corrimiento Lab de la tez) y «pelo_color» sacan personas distintas de
#     un mismo avatar; «quita_uv» retira gorras y quepis que vienen dentro de la cabeza.
import json
import math
import os
import shutil
import struct
import subprocess
import sys

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from PIL import Image, ImageDraw, ImageFilter

import escultura
import glb
import prendas
import rostro
from prendas import _islas as islas_uv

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
TEX_C = 1024   # lado al que se hornea el músculo antes de reducirlo a TEX_N
TEX_K = 2048   # lado al que se pinta la cabeza antes de reacomodarla en TEX (rostro.py)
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
          "quieto": ANIM + "all_animations_max_motextr_static/f_idle_breathe_02.max.fbx"},
    "m": {"caminar": ANIM + "all_animations_max_motextr_xy/m_walk_neutral.max.fbx",
          "quieto": ANIM + "all_animations_max_motextr_static/m_idle_breathe_02.max.fbx"},
}

# sup / inf: nombre del material de la prenda de arriba y de la de abajo (iguales = vestido).
# colores: color por omisión de cada prenda (nombre de PALETA o #hex).
# quita: materiales del FBX cuyas caras se eliminan (gorras, etc.).
# Piezas (ver «costura»): `fuente` pone cabeza y pelo; `arriba`, `abajo` y `pies` dicen de qué avatar sale cada
# prenda («A17» = Adults/*_Adult_17, B = Business, M = Medical, S = Sports, P = Party, C = Police, W = Wood).
LINO = dict(sup="camisa", inf="pantalon")
MAXI = dict(pies="P02", zapato="#b98a5a", falda=dict(largo=0.13, vuelo=0.085))
MIDI = dict(pies="P02", zapato="#a9825c", falda=dict(largo=0.44, pliegue=0.020, vuelo=0.085))
ELLA = dict(sexo="f", rol="staff", uniforme=True, sup="vestido", inf="vestido", colores={"vestido": "marfil", "vivo": "bronce"}, **MIDI)
EL = dict(sexo="m", rol="staff", uniforme=True, zapato="#3a2a20", colores={"camisa": "marfil", "pantalon": "marino", "vivo": "bronce"}, **LINO)
PERSONAS = [
    # ── huéspedes: lino blanco y crudo, camisas ligeras, faldas largas con vuelo, sandalias ──
    dict(id="p01", sube=0.035, corta=0.292, arriba="S02", fuente="A01", abajo="A17", zapato="#c7a27a", sexo="f", rol="huesped", nota="rubia, coleta; top corto de tirantes y pantalón de lino a la cintura",
         colores={"camisa": "blanco", "pantalon": "arena"}, **LINO),
    dict(id="p02", barba3=True, fuente="A08", zapato="#7a5535", sexo="m", rol="huesped", nota="castaño; camisa de lino arremangada y pantalón recto",
         colores={"camisa": "celeste", "pantalon": "lino"}, **LINO),
    dict(id="p03", fuente="A03", sin_tatuaje=True, abajo="A17", zapato="#c7a27a", sexo="f", rol="huesped", nota="pelo negro suelto; blusa de tirantes y pantalón de lino",
         colores={"camisa": "coral", "pantalon": "lino"}, **LINO),
    dict(id="p04", solape=0.08, barba3=0.6, fuente="B01", arriba="A11", abajo="S04", plancha=dict(ancho=0.94, tobillo=1.0), zapato="#d8d2c4", sexo="m", rol="huesped", nota="pelo oscuro; camisa de lino de manga corta y bermuda",
         colores={"camisa": "blanco", "pantalon": "arena"}, **LINO),
    dict(id="p05", corta=0.292, arriba="S02", fuente="P02", plano=dict(sup=0.92), sup="camisa", inf="falda", sexo="f", rol="huesped", nota="morena, pelo afro; top corto de tirantes y falda larga",
         colores={"camisa": "mostaza", "falda": "blanco"}, **dict(MAXI, falda=dict(largo=0.13, vuelo=0.085, cintura=0.115))),
    dict(id="p06", perfila=True, abierta=True, pespuntes=False, plano=dict(sup=0.95), expresion={"44": 0.95, "45": 0.95, "07": 0.25, "08": 0.25, "03": 0.25}, fuente="A12", tono=(7.0, 0.5, 2.0), zapato="#8a6a48", sexo="m", rol="huesped", nota="piel oscura, pelo corto; camisa de lino abierta y pantalón recto",
         colores={"camisa": "celeste", "pantalon": "arena"}, **LINO),
    dict(id="p07", expresion={"44": 0.8, "45": 0.8, "03": 0.30, "07": 0.25, "08": 0.25}, maquillaje=0.6, iris="#3a2214", fuente="A14", arriba="A03", sin_tatuaje=True, sexo="f", rol="huesped", nota="morena, melena castaña; blusa de tirantes y falda larga",
         colores={"camisa": "coral", "pantalon": "blanco"}, tono=(-7.0, 1.0, 4.0), **LINO, **MAXI),
    dict(id="p08", fuente="A10", tono=(1.0, 2.0, -7.0), arriba="A09", zapato="#d8d2c4", sexo="m", rol="huesped", nota="rasgos asiáticos; playera lisa y pantalón de lino",
         plano=dict(sup=0.85), colores={"camisa": "marino", "pantalon": "lino"}, **LINO),
    dict(id="p09", fuente="A17", zapato="#c7a27a", sexo="f", rol="huesped", nota="rubia, moño; playera ligera y pantalón de lino, zapato bajo",
         colores={"camisa": "salvia", "pantalon": "blanco"}, **LINO),
    dict(id="p10", reacomoda=True, sube=0.06, abierta=True, pespuntes=False, plano=dict(sup=0.95), expresion={"44": 0.75, "45": 0.75, "03": 0.3}, iris="#3a2214", barba3=True, fuente="M01", arriba="A12", abajo="S04", plancha=dict(ancho=0.94, tobillo=1.0), zapato="#d8d2c4", sexo="m", rol="huesped", nota="moreno, pelo negro ondulado; camisa de lino abierta y short",
         colores={"camisa": "terracota", "pantalon": "arena"}, tono=(-7.0, 0.5, 0.5), **LINO),
    dict(id="p11", fuente="A15", sup="camisa", inf="falda", sexo="f", rol="huesped", nota="castaña, pelo largo suelto; blusa de lino y falda larga",
         colores={"camisa": "blanco", "falda": "marino"}, **MAXI),
    dict(id="p12", playa=True, sube=0.075, abajo="S04", fuente="A16", arriba="S01", zapato="#8a6a48", sexo="m", rol="huesped", nota="rubio, pelo corto; short de baño y torso al sol", tono=(-3.0, 1.0, 3.0),
         colores={"camisa": "petroleo", "pantalon": "arena"}, **LINO),
    # ── personal: ellas de vestido a media pierna, ellos de camisa y pantalón; todos con bordado y placa ──
    dict(id="p13", expresion={"44": 0.75, "45": 0.75, "03": 0.25}, iris="#3a2214", fuente="A05", plano=dict(sup=0.9), arriba="M01", nota="pelo negro corto; vestido de lino con cinturón, a media pierna", **ELLA),
    dict(id="p14", barba3=True, fuente="B06", nota="castaño oscuro; camisa de lino de manga larga y pantalón", **EL),
    # ── más huéspedes ──
    dict(id="p15", pies="P02", short=0.70, sube=0.035, abajo="A17", corta=0.287, sin_fondo=True, iris="#3a2214", fuente="A12", arriba="A17", sexo="f", rol="huesped", nota="castaña rojiza, fleco; playera corta y short de lino",
         colores={"camisa": "blanco", "pantalon": "arena"}, **LINO),
    dict(id="p16", expresion={"44": 0.75, "45": 0.75, "03": 0.45, "01": -0.5, "02": -0.5}, fuente="C07", quita_uv=[(0.12, 0.575, 1.0, 0.855), (0.32, 0.855, 1.0, 1.0)], arriba="A06", abajo="A08", zapato="#7a5535", sexo="m", rol="huesped", nota="moreno, barba cuidada; playera de lino de manga larga y pantalón",
         colores={"camisa": "blanco", "pantalon": "arena"}, **LINO),
    dict(id="p17", sube=0.035, corta=0.292, fuente="A08", arriba="S02", abajo="A17", plancha=dict(ancho=1.0, tobillo=1.0), zapato="#c7a27a", sexo="f", rol="huesped", nota="castaña, pelo largo; top corto de tirantes y pantalón amplio de lino",
         colores={"camisa": "blanco", "pantalon": "celeste"}, **LINO),
    dict(id="p18", fuente="A02", arriba="A08", zapato="#7a5535", sexo="m", rol="huesped", nota="castaño; camisa de lino arremangada y pantalón",
         colores={"camisa": "terracota", "pantalon": "lino"}, **LINO),
    dict(id="p19", fuente="A13", arriba="M01", abajo="A17", zapato="#c7a27a", sexo="f", rol="huesped", lentes="sol", nota="rubia, pelo corto; túnica de lino y pantalón; lentes de sol",
         plano=dict(sup=0.8), colores={"camisa": "salvia", "pantalon": "blanco"}, **LINO),
    dict(id="p20", holgado=0.4, abajo="S04", fuente="S01", arriba="S04", zapato="#d8d2c4", sexo="m", rol="huesped", lentes="vista", nota="rubio, barba corta; playera sin mangas y short; anteojos",
         plano=dict(sup=0.85), colores={"camisa": "lino", "pantalon": "marino"}, **LINO),
    dict(id="p21", fuente="A07", arriba="A01", sup="camisa", inf="falda", sexo="f", rol="huesped", lentes="vista", nota="pelo castaño claro; camisa de lino y falda larga; anteojos",
         colores={"camisa": "blanco", "falda": "terracota"}, **MAXI),
    dict(id="p22", playa=True, sin_tatuaje=True, sube=0.075, barba3=0.6, fuente="C06", quita_uv=[(0.12, 0.575, 1.0, 0.855), (0.32, 0.855, 1.0, 1.0)], arriba="S01", abajo="S04", plancha=dict(ancho=0.94, tobillo=1.0), zapato="#d8d2c4", sexo="m", rol="huesped", nota="atlético; short de baño y torso al sol",
         plano=dict(sup=0.85), colores={"camisa": "blanco", "pantalon": "marino"}, **LINO),
    dict(id="p23", corta=0.292, fuente="A15", sin_collar=True, arriba="S02", pelo_color="#b9935f", iris="#5f7f94", bella=dict(quijada=0.11, nariz=0.17, ojo=0.10, pomulo=0.0018), sexo="f", rol="huesped", nota="rubia, melena larga ondulada; top corto de tirantes y falda larga",
         colores={"camisa": "blanco", "pantalon": "celeste"}, **LINO, **dict(MAXI, falda=dict(largo=0.13, vuelo=0.085, cintura=0.115))),
    dict(id="p24", fuente="B05", arriba="A11", zapato="#7a5535", sexo="m", rol="huesped", lentes="sol", barba3=0.5, nota="moreno, pelo corto; camisa de manga corta y pantalón de lino; lentes de sol",
         colores={"camisa": "marino", "pantalon": "lino"}, **LINO),
    dict(id="p25", pies="P02", short=0.70, fuente="S02", abajo="A17", zapato="#c7a27a", sexo="f", rol="huesped", nota="rasgos asiáticos, pelo negro recogido; blusa de tirantes y short de lino",
         colores={"camisa": "coral", "pantalon": "blanco"}, **LINO),
    dict(id="p26", abierta=True, pespuntes=False, plano=dict(sup=0.95), expresion={"44": 0.75, "45": 0.75, "03": 0.3}, pelo_color="#120e0c", fuente="B05", tono=(-11.0, 1.0, 1.0), barba3=True, arriba="A12", zapato="#7a5535", sexo="m", rol="huesped", nota="piel oscura, pelo muy corto, barba; camisa de lino abierta y pantalón",
         colores={"camisa": "salvia", "pantalon": "lino"}, **LINO),
    # ── más personal ──
    dict(id="p27", fuente="B04", arriba="A15", nota="pelo oscuro recogido; vestido camisero de lino a media pierna", **ELLA),
    dict(id="p28", barba3=0.8, fuente="B03", arriba="A08", nota="pelo oscuro corto; camisa de lino arremangada y pantalón", **EL),
    dict(id="p29", fuente="S01", arriba="A01", nota="castaña; vestido camisero de lino a media pierna", **ELLA),
    dict(id="p30", cejas=0.75, fuente="B02", bella=dict(parpado=5.0, parpado_bajo=1.0), tono=(-3.0, 1.0, 1.0), arriba="A11", nota="rasgos asiáticos, pelo negro; camisa de lino de manga corta y pantalón", **EL),
    dict(id="p31", fuente="A11", arriba="A17", tela={"vestido": "punto"}, nota="pelo castaño; vestido de punto fino a media pierna", **ELLA),
    dict(id="p32", iris="#3a2214", barba3=True, fuente="S04", tono=(-13.0, 0.5, 3.0), pelo_color="#17110e", arriba="A08", nota="moreno, barba; camisa de lino arremangada y pantalón", **EL),
    dict(id="p33", expresion={"44": 0.8, "45": 0.8, "03": 0.30, "07": 0.25, "08": 0.25}, pelo_color="#17110f", iris="#3a2214", maquillaje=0.3, fuente="A14", arriba="M01", plano=dict(sup=0.9), nota="morena, pelo negro; vestido de lino a media pierna", tono=(-13.0, 1.5, 3.0), **ELLA),
    dict(id="p34", barba3=0.7, fuente="A20", tono=(-5.0, -3.0, 5.0), arriba="A08", nota="moreno claro; camisa de lino arremangada y pantalón", **EL),
    dict(id="p35", quita_uv=[(0.14, 0.685, 0.215, 0.815)], solape=0.03, fuente="B01", arriba="A01", nota="piel oscura, pelo negro corto; vestido camisero de lino", **ELLA),
    dict(id="p36", expresion={"44": 0.75, "45": 0.75, "03": 0.3}, iris="#3a2214", fuente="A07", arriba="A11", nota="moreno, pelo negro corto; camisa de lino de manga corta y pantalón", tono=(-8.0, 0.0, 0.0), **EL),
]

# Ellos: unos de facciones y cuerpo marcados (quijada, ceja, pómulo, músculo); los demás, suaves (escultura.py, tablas CARA y CUERPO)
MARCADOS = set("p02 p04 p06 p10 p14 p16 p20 p22 p26 p28 p32".split())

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
    piezas = sorted(set((q, p["sexo"]) for p in personas for q in (p["fuente"], p.get("arriba"), p.get("abajo"), p.get("pies"), p.get("pelo"),
                                                                   _fuente("S01", p["sexo"])) if q))      # S01: el cuerpo que mide las faldas
    for fuente, sexo in piezas:
        base = "Assets/Avatars/%s/" % fuente
        nombre = fuente.split("/")[-1]
        for r in arbol:
            if r == base + "Export/%s.fbx" % nombre or (r == base + "Export/%s_facial.fbx" % nombre and any(q["fuente"] == fuente for q in personas)) or (
                    r.startswith(base + "Textures/") and r.endswith(("_color.tga", "_normal.tga", "_specular.tga"))):
                pedir.append(r)
        for c in CLIPS[sexo].values():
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
BELLEZA = {      # párpado sup. e inf. (°), canto externo (m), comisura (m), cuello, cabeza, cintura y piernas (proporción). La cara y el músculo: escultura.py
    "f": dict(parpado=6.5, parpado_bajo=2.5, canto=0.0013, sonrisa=0.0009, cuello=0.05, cabeza=0.045, cintura=0.095, piernas=0.050),
    "m": dict(parpado=6.8, parpado_bajo=2.5, canto=0.0003, sonrisa=0.0006, cuello=0.0, cabeza=0.035, cintura=0.060, piernas=0.040),
}


def _sube(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _lee_gestos(me):
    G = np.zeros((len(N_GESTOS), len(me.vertices) * 3), np.float32)
    for j in range(len(N_GESTOS)):
        if me.attributes.get("_G%d" % j):
            me.attributes["_G%d" % j].data.foreach_get("vector", G[j])
    return G.reshape(len(N_GESTOS), -1, 3).astype(float)


def _pon_gestos(me, G):
    for j in range(len(N_GESTOS)):
        if me.attributes.get("_G%d" % j):
            me.attributes["_G%d" % j].data.foreach_set("vector", G[j].astype(np.float32).ravel())


def _esfera(P):
    """Centro de la esfera que mejor pasa por los puntos P (el globo del ojo es sólo un casquete)."""
    A = np.concatenate([2 * P, np.ones((len(P), 1))], 1)
    return np.linalg.lstsq(A, (P ** 2).sum(1), rcond=None)[0][:3]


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
    T = dict(escultura.CARA[p["tipo"]])
    for k in sorted(T):
        T[k] *= 1.0 + 0.3 * (azar.rand() - 0.5)
    for k, v in (p.get("bella") or {}).items():
        (K if k in K else T)[k] = v
    me = malla.data
    nV = len(me.vertices)
    co = np.zeros(nV * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    W, nombres = pesos(malla, arm)
    G = _lee_gestos(me)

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
            co[:, 0] += d[:, 0] * T["ojo"] * g                 # ojo más grande (globo y párpados juntos)
            co[:, 2] += d[:, 2] * T["ojo"] * g
            q = c + np.array([sx * 0.0165, -0.006, 0.0])       # canto externo apenas arriba: almendrado
            co[:, 2] += K["canto"] * np.exp(-((co - q) ** 2).sum(1) / (2 * 0.006 ** 2))
            for nombre, grados in (("EyeBlinkTop", K["parpado"]), ("EyeBlinkBottom", -K["parpado_bajo"])):
                a = np.radians(grados) * w("Bip01 %s%s" % (s_, nombre))    # gira sobre el globo, como al parpadear
                y, z = co[:, 1] - c[1], co[:, 2] - c[2]
                antes = co.copy()
                co[:, 1] = c[1] + y * np.cos(a) - z * np.sin(a)
                co[:, 2] = c[2] + y * np.sin(a) + z * np.cos(a)
                G[0] -= (co - antes) * (np.abs(G[0]).max(1) > 1e-5)[:, None]      # al parpadear, el párpado llega al mismo cierre
            mc = w("Bip01 %sMouthCorner" % s_)                  # comisura: media sonrisa
            co[:, 2] += K["sonrisa"] * mc
            co[:, 0] += sx * 0.0005 * mc
        escultura.facciones(co, w, lambda n: h(n) if n in nombres else None, T, xm)
        if K["cuello"]:
            eje = h("Bip01 Neck")
            wn = np.clip(w("Bip01 Neck"), 0, 1)
            co[:, 0] = eje[0] + (co[:, 0] - eje[0]) * (1 - K["cuello"] * wn)
            co[:, 1] = eje[1] + (co[:, 1] - eje[1]) * (1 - K["cuello"] * wn)
        for s_ in ("L", "R"):                                   # la mirada: el globo gira sobre su centro
            vs = w("Bip01 %sEye" % s_) > 0.5
            if vs.sum() > 8:
                q = co[vs] - _esfera(co[vs])
                a = np.radians(GRADOS_MIRA)
                sn, cs = np.sin(a), np.cos(a)
                G[4][vs] = np.stack([q[:, 0] * cs - q[:, 1] * sn, q[:, 0] * sn + q[:, 1] * cs, q[:, 2]], 1) - q
                G[5][vs] = np.stack([q[:, 0], q[:, 1] * cs + q[:, 2] * sn, -q[:, 1] * sn + q[:, 2] * cs], 1) - q
        G *= 1 - K["cabeza"]
        _pon_gestos(me, G)
        # cabeza un poco más chica (todo lo que cuelga de ella: cara, pelo): más «cabezas» de estatura
        fam = [i for i, n in enumerate(nombres) if any(k in n for k in ("Head", "Eye", "Jaw", "Lip", "Mouth", "brow", "Brow", "Cheek", "Nose", "Tongue"))]
        wh = np.clip(W[:, fam].sum(1), 0, 1)
        piv = h("Bip01 Head")
        co[:] = piv + (co - piv) * (1 - K["cabeza"] * wh)[:, None]
    # cintura
    if "Bip01 Pelvis" in nombres:
        zp = h("Bip01 Pelvis")[2]
        brazos = [i for i, n in enumerate(nombres) if any(k in n.lower() for k in ("arm", "hand", "finger", "clavicle"))]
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
    if p.get("_cintura"):
        p["_cintura"] = estira(p["_cintura"])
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
    # ── músculo: el volumen mueve la malla; los surcos finos se hornean luego en el relieve (texturas) ──
    p["_H"] = {k: h("Bip01 " + n) for k, n in dict(pelvis="Pelvis", muslo="L Thigh", pierna="L Calf", pie="L Foot", brazo="L UpperArm", antebrazo="L Forearm", mano="L Hand").items()}
    clase, d = datos_de(malla)
    F = np.array(d["mats"], dtype=object)[d["mi"]] == "body"
    vol, _ = escultura.musculo(co, escultura.partes_de(W, nombres), p["_H"], p["sexo"], _cuerpo_de(p))
    s_ = escultura._solda(co)
    N = np.zeros((s_.max() + 1, 3))
    cn = np.zeros(len(me.loops) * 3, np.float32)
    me.corner_normals.foreach_get("vector", cn)
    np.add.at(N, s_[d["tv"][F].ravel()], cn.reshape(-1, 3, 3)[F].reshape(-1, 3))
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    suyo = np.zeros(len(co), bool)
    suyo[np.unique(d["tv"][F])] = True
    co[suyo] += (N[s_] * vol[:, None])[suyo]
    me.vertices.foreach_set("co", co.ravel())
    me.update()


def _cuerpo_de(p):
    return {k: v * p.get("musculo", 1.0) for k, v in escultura.CUERPO[p["tipo"]].items()}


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
    if (clave, tipo) in p.get("_tx", {}):        # atlas ya compuesto con piezas de varios avatares
        return p["_tx"][(clave, tipo)]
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
        cc = datos["co"][datos["tv"][cab]].mean(1)           # y además adelante: en ese rincón algunas traen la coleta
        frente = (cc[:, 1] < cc[isla == grande][:, 1].min() + 0.12) & (cc[:, 2] > cc[:, 2].max() - 0.23) & (cc[:, 2] < cc[:, 2].max() - 0.06)      # ni el escote (de otro avatar: isla aparte) ni la coronilla
        res[cab] = (isla != grande) & (cen[:, 0] < b[2]) & (1 - cen[:, 1] > b[1]) & frente
    datos["boca_ojo"] = res
    return res


def mascara_boca_ojo(datos, n):
    """Lo mismo en texeles (0..1), con un margen de 3 px."""
    im = _mascara(datos["tuv"], np.nonzero(caras_boca_ojo(datos))[0], n)
    return np.asarray(im.filter(ImageFilter.MaxFilter(7))).astype(np.float32) / 255.0


class _Extremo(ImageFilter.MultibandFilter):
    """Máximo (o mínimo) en una ventana cuadrada: igual que MaxFilter/MinFilter de Pillow, diez veces más rápido (por ejes)."""

    def __init__(self, lado, op=np.maximum):
        self.r, self.op = lado // 2, op

    def filter(self, nucleo):
        a = np.asarray(Image.Image()._new(nucleo))
        for eje in (0, 1):
            a = np.moveaxis(a, eje, 0)
            b = a.copy()
            for k in range(1, self.r + 1):
                b[k:] = self.op(b[k:], a[:-k])
                b[:-k] = self.op(b[:-k], a[k:])
            a = np.moveaxis(b, 0, eje)
        return Image.fromarray(np.ascontiguousarray(a)).im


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
    yy, xx = rostro._malla(n)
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
    yy, xx = rostro._malla(n)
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
            ceja = ceja * _sube(5, 20, ref[0] - _desenfoca(L[..., 0], n / 700.0))       # solo donde de verdad hay ceja: nunca aclara la piel
            hebra = azar[((xx * lado + yy * 1.7) * n * 0.9).astype(int) % len(azar)]
            L[..., 0] *= 1 - (0.22 * hebra + (0.05 if p["sexo"] == "m" else 0.0)) * ceja
            m = np.where(ceja > 0, np.minimum(m, 0.35 + 0.65 * _desenfoca(m, n / 700.0)), m)
    if p.get("cejas"):                                       # cejas casi borradas: se dibujan, con pelitos
        for cx, lado in ((0.42, -1), (0.58, 1)):
            t = (xx - cx) * lado / 0.05                      # −1 (entrecejo) … +1 (cola)
            y0 = 0.2505 - 0.0045 * np.clip(t, -1, 0.5) + 0.016 * np.clip(t - 0.35, 0, 1)
            ancho = 0.0052 - 0.0026 * np.clip(t, 0, 1)
            forma = np.exp(-((yy - y0) / ancho) ** 2 / 2) * _sube(-1.15, -0.8, t) * (1 - _sube(0.62, 0.95, t))
            hebra = azar[((xx * lado + yy * 1.7) * n * 0.9).astype(int) % len(azar)]
            osc = np.clip(float(p["cejas"]) * forma * (0.45 + 0.5 * hebra), 0, 0.8) * valido
            L[..., 0] *= 1 - osc
            L[..., 1] *= 1 - 0.4 * osc
            L[..., 2] *= 1 - 0.3 * osc
    luz = (2.6 * (_g(xx, yy, .372, .312, .034, .016) + _g(xx, yy, .628, .312, .034, .016)) + 2.4 * _g(xx, yy, .5, .30, .007, .038)
           + 2.0 * _g(xx, yy, .5, .3765, .012, .005) + 3.2 * (_g(xx, yy, .425, .320, .030, .011) + _g(xx, yy, .575, .320, .030, .011)))
    L[..., 0] += luz * cara
    # línea de la boca: rojiza y suave, no una raya negra
    linea = _caja(xx, yy, (0.438, 0.384, 0.562, 0.426), 0.004) * valido
    hondo = np.maximum((ref[0] - 34) - L[..., 0], 0) * linea
    L[..., 0] += 0.75 * hondo
    L[..., 1] += np.minimum(hondo * 0.35, 9)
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
                L[..., i_] += sombra[i_] * 0.3 * fuerza * g
            # cuenca pintada (oscura) → su borde de arriba es la línea de pestañas
            dentro = ((L[..., 0] < ref[0] - 20) & (_caja(xx, yy, (k[0] - .008, k[1] - .004, k[2] + .008, k[3] + .004), 0.002) > 0.5)).astype(np.uint8) * 255
            hueco = Image.fromarray(dentro)
            anillo = (np.asarray(hueco.filter(_Extremo(2 * max(1, n // 400) + 1))) > 0) & (dentro == 0)
            arriba = 1 - _sube(ey - 0.004, ey + 0.006, yy)
            alas = 1 + 0.6 * _sube(0.0, 0.03, fuera * (xx - ex))                    # más grueso hacia afuera
            linea = np.clip(_desenfoca((anillo * arriba).astype(np.float32), n / 700.0) * 1.5 * alas, 0, 1) * 0.30 * fuerza
            # pestañas: la misma línea, corrida hacia arriba en hebras
            hebras = (np.random.RandomState(7).rand(n) > 0.45).astype(np.float32)[None, :]
            largo = max(2, n // 300)
            pest = np.zeros((n, n), np.float32)
            base = (anillo * arriba).astype(np.float32)
            for dz in range(1, largo + 1):
                pest[:-dz] = np.maximum(pest[:-dz], base[dz:] * (1 - dz / (largo + 1.0)))
            pest = np.clip(_desenfoca(pest * hebras, 0.6) * 1.6, 0, 1) * 0.10 * fuerza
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


def _limpia_orilla(img, datos, cabeza):
    """La piel junto a la unión del cuello trae en su orilla un ribete que el retoque no alcanza (se veía como una raya en el pecho):
    ahí se prolonga el color de más adentro. `cabeza` dice si la imagen es la de la cabeza o la del cuerpo."""
    tv, tuv, co, n = datos["tv"], datos["tuv"], datos["co"], img.shape[0]
    cab = np.array([datos["mats"][i] == "head" for i in datos["mi"]])
    f1, f2 = np.nonzero(cab)[0], np.nonzero(datos["piel"] & ~cab)[0]
    suyas, otras = (f1, f2) if cabeza else (f2, f1)
    de_otra = {tuple(q) for q in np.round(co[np.unique(tv[otras])], 4)}
    puntos = [tuv[f, k] for f in suyas for k in range(3) if tuple(np.round(co[tv[f, k]], 4)) in de_otra]
    print("   orilla del escote (%s): %d puntos" % ("cabeza" if cabeza else "cuerpo", len(puntos)))
    if len(puntos) < 4:
        return img
    im = Image.new("L", (n, n), 0)
    dib, r = ImageDraw.Draw(im), n * 0.022
    for u, v in puntos:
        x, y = (u % 1.0) * n, (1 - v % 1.0) * n
        dib.ellipse((x - r, y - r, x + r, y + r), fill=255)
    zona = np.clip(_desenfoca(np.asarray(im).astype(np.float32) / 255.0, n * 0.006) * 1.4, 0, 1)
    if cabeza:                                               # sólo la pieza grande: los mechones sueltos no son piel
        isla_ = islas_uv(tuv[suyas])
        suyas = suyas[isla_ == np.bincount(isla_).argmax()]
    todo = _mascara(tuv, suyas, n)
    mete = int(n * 0.012) * 2 + 1
    chico = todo.resize((n // 2, n // 2), Image.BILINEAR).filter(ImageFilter.MinFilter(max(3, mete // 2 | 1))).resize((n, n), Image.BILINEAR)
    dentro = (np.asarray(chico) > 200).astype(np.float32)
    sal, peso = np.zeros_like(img), np.zeros((n, n), np.float32)
    for sg in (0.006, 0.014, 0.03):                          # del más cercano al más lejano: siempre hay de dónde tomar
        b = _desenfoca(dentro, n * sg)
        v = np.stack([_desenfoca(img[..., k] * dentro, n * sg) for k in range(3)], -1) / np.maximum(b, 1e-3)[..., None]
        w = np.clip(b * 6, 0, 1) * (1 - peso)
        sal += v * w[..., None]
        peso += w
    w = zona * (1 - _desenfoca(dentro, n * 0.002)) * np.clip(peso * 1.05, 0, 1)
    if not cabeza:                                           # la tela vecina no se toca
        tela = np.nonzero(~datos["piel"] & ~cab)[0]
        w = w * (1 - (np.asarray(_mascara(tuv, tela, n).filter(_Extremo(3))) > 0)) if len(tela) else w
    w = w[..., None]
    return (img * (1 - w) + sal / np.maximum(peso, 1e-3)[..., None] * w).astype(np.float32)


def _cose_cuello(c, cuerpo, datos, m):
    """La piel de la cabeza (que baja hasta el escote) y la del cuerpo vienen de texturas distintas:
    tras el retoque quedaba un escalón de tono en la costura (un «babero» más claro en el pecho).
    Mide la diferencia en los vértices de la costura y la reparte por el cuello de la cabeza."""
    tv, tuv, co = datos["tv"], datos["tuv"], datos["co"]
    cab = np.array([datos["mats"][i] == "head" for i in datos["mi"]])
    de_cabeza = {}
    for f in np.nonzero(cab)[0]:
        for k in range(3):
            de_cabeza.setdefault(tuple(np.round(co[tv[f, k]], 4)), tuv[f, k] * 0.8 + tuv[f].mean(0) * 0.2)      # la muestra, un poco hacia adentro
    pares = []
    for f in np.nonzero(datos["piel"] & ~cab)[0]:
        for k in range(3):
            uv = de_cabeza.get(tuple(np.round(co[tv[f, k]], 4)))
            if uv is not None:
                pares.append((uv, tuv[f, k] * 0.8 + tuv[f].mean(0) * 0.2))
    if len(pares) < 4:
        return c
    n1, n2 = c.shape[0], cuerpo.shape[0]

    def toma(img, uv, n):
        x = int(np.clip((uv[0] % 1.0) * n, 2, n - 3))
        y = int(np.clip((1 - uv[1] % 1.0) * n, 2, n - 3))
        return img[y - 2:y + 3, x - 2:x + 3].reshape(-1, 3).mean(0)
    dd = np.array([_lab(toma(cuerpo, b, n2)[None])[0] - _lab(toma(c, a, n1)[None])[0] for a, b in pares])
    d = np.median(dd, 0)
    dd = np.where(np.abs(dd - d).max(1)[:, None] > 14, d, dd)      # muestra que cayó en la tela o en el fondo
    num, den = np.zeros((n1 // 4, n1 // 4, 3), np.float32), np.zeros((n1 // 4, n1 // 4), np.float32)
    gy, gx = np.mgrid[0:n1 // 4, 0:n1 // 4] / (n1 / 4.0)
    for (a, _), e in zip(pares, dd):                               # cada tramo de costura con su propia diferencia
        g = np.exp(-((gx - a[0] % 1.0) ** 2 + (gy - (1 - a[1] % 1.0)) ** 2) / (2 * 0.022 ** 2)) + 1e-6
        num += (g[..., None] * e).astype(np.float32)
        den += g.astype(np.float32)
    campo = num / den[..., None]
    d = np.stack([np.asarray(Image.fromarray(campo[..., k].astype(np.float32)).resize((n1, n1), Image.BICUBIC)) for k in range(3)], -1)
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


def _tinte_pelo(a, peso, destino, fuerza=1.0, parejo=0.0, todo=False):
    """Lleva el pelo (donde `peso`) al color `destino` (#hex) conservando el dibujo de los mechones."""
    if peso.sum() < 1:
        return a
    L = L0 = _lab(a)
    medio = (L * peso[..., None]).reshape(-1, 3).sum(0) / peso.sum()
    if parejo and L.shape[0] > 64:                           # de oscuro a claro: las manchas de sombra del original no se vuelven manchas cafés
        w, r = np.clip(peso, 0, 1).astype(np.float32), L.shape[0] / 60.0
        k = np.maximum(_desenfoca(w, r), 0.02)
        for i, (e, o) in enumerate(((100, 0), (120, 60), (120, 60))):
            ancho = (_desenfoca((L[..., i] + o) / e * w, r) / k) * e - o
            L = L.copy() if i == 0 else L
            L[..., i] -= parejo * (ancho - medio[i])
        L[..., 0] = medio[0] + np.maximum(L[..., 0] - medio[0], -14 - 0.25 * np.maximum(medio[0] - L[..., 0] - 14, 0))
    h = hexa(destino).lstrip("#")
    meta = _lab(np.array([[int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]]))[0]
    k = float(np.clip((meta[0] + 12) / (medio[0] + 12), 0.45, 1.5))     # el contraste acompaña a la claridad
    N = np.empty_like(L)
    N[..., 0] = np.clip(meta[0] + (L[..., 0] - medio[0]) * k, 0, 100)
    N[..., 1] = meta[1] + (L[..., 1] - medio[1]) * 0.4
    N[..., 2] = meta[2] + (L[..., 2] - medio[2]) * 0.4
    w = (np.full_like(peso, fuerza) if todo else peso * fuerza)[..., None]
    return _lab_a_rgb(L0 * (1 - w) + N * w)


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


def _piel_de_cuello(datos, sel):
    """De las caras `sel`, las que pertenecen a la isla principal de la cabeza (cara, cuello y escote)."""
    f = np.nonzero(np.array([datos["mats"][i] == "head" for i in datos["mi"]]))[0]
    k = np.concatenate([np.round(datos["co"][datos["tv"][f]] * 1e5), np.round(datos["tuv"][f] * 4096)], -1).astype(np.int64).reshape(-1, 5)
    _, inv = np.unique(k, axis=0, return_inverse=True)
    t = inv.reshape(-1, 3)
    e = np.arange(t.max() + 1)
    for _ in range(400):                                     # etiqueta mínima por vecindad
        q = e[t].min(1)
        n = e.copy()
        for j in range(3):
            np.minimum.at(n, t[:, j], q)
        n = n[n]
        if (n == e).all():
            break
        e = n
    et = e[t[:, 0]]
    fuera = np.zeros(len(sel), bool)
    s = sel[f]
    if s.any():
        ids, cu = np.unique(et[s], return_counts=True)
        fuera[f[et == ids[np.argmax(cu)]]] = True
    return fuera


def _pespuntes(datos, sel, n):
    """Orillas y costuras de una prenda, dibujadas sobre su desplegado. Una arista de la tela sin tela al otro lado es
    orilla (dobladillo, puño, escote); si hay tela pero en otra isla del UV, es costura (costados, hombros, mangas).
    Devuelve (doblez 0..1, puntada 0..1, costura 0..1) en imágenes de n px."""
    co, tv, tuv = datos["co"], datos["tv"], datos["tuv"]
    f = np.nonzero(sel)[0]
    _, inv = np.unique(np.round(co * 1e4).astype(np.int64), axis=0, return_inverse=True)
    k = inv.reshape(-1)[tv[f]]
    E = np.concatenate([k[:, [0, 1]], k[:, [1, 2]], k[:, [2, 0]]])
    U = np.concatenate([tuv[f][:, [0, 1]], tuv[f][:, [1, 2]], tuv[f][:, [2, 0]]])
    g = E[:, 0] > E[:, 1]
    E[g], U[g] = E[g][:, ::-1], U[g][:, ::-1]
    _, ie, cu = np.unique(E, axis=0, return_inverse=True, return_counts=True)
    ie = ie.reshape(-1)
    orden = np.argsort(ie, kind="stable")
    ini = np.concatenate([[0], np.cumsum(cu)[:-1]])
    junta = np.zeros(len(cu), bool)
    dos = np.nonzero(cu >= 2)[0]
    junta[dos] = np.abs(U[orden[ini[dos]]] - U[orden[ini[dos] + 1]]).max((1, 2)) > 2e-3
    P = co[tv[f]]
    area = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1).sum()
    q = tuv[f]
    area_uv = np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])).sum()
    ppm = math.sqrt(area_uv / max(area, 1e-9)) * n            # pixeles por metro de tela

    def raya(cuales, ancho):
        im = Image.new("L", (n, n), 0)
        dr = ImageDraw.Draw(im)
        a = max(1, int(round(ancho * ppm)))
        for (u0, v0), (u1, v1) in U[cuales]:
            x0, y0, x1, y1 = u0 * n, (1 - v0) * n, u1 * n, (1 - v1) * n
            dr.line((x0, y0, x1, y1), fill=255, width=a)
            if a > 3:
                for x, y in ((x0, y0), (x1, y1)):
                    dr.ellipse((x - a / 2, y - a / 2, x + a / 2, y + a / 2), fill=255)
        return np.asarray(im).astype(np.float32) / 255
    orilla, cos_ = cu[ie] == 1, junta[ie]
    toca = inv.reshape(-1)[np.unique(tv[np.array([datos["mats"][i] == "head" for i in datos["mi"]])])]
    orilla &= ~np.isin(E, toca).all(1)
    dentro = np.asarray(_mascara(tuv, f, n)).astype(np.float32) / 255
    doblez = raya(orilla, 0.026) * dentro
    punt = np.clip(raya(orilla, 0.025) - raya(orilla, 0.021), 0, 1) * dentro
    yy, xx = np.mgrid[0:n, 0:n]
    punt *= ((xx + yy) % max(4, int(0.0048 * ppm)) < max(3, int(0.0034 * ppm)))      # puntadas, no raya corrida
    costura = raya(cos_, 0.0028) * dentro
    return _desenfoca(doblez, 0.8), _desenfoca(punt.astype(np.float32), 0.6), _desenfoca(costura, 0.8)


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
    en_atlas = np.array([datos["mats"][i] == "body" for i in datos["mi"]])     # la falda cosida no usa el atlas
    clase = np.where(en_atlas | (clase == "otro"), clase, "otro")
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
    mp = np.asarray(_mascara(tuv, np.nonzero(datos["piel"])[0], n).filter(_Extremo(5))).astype(np.float32) / 255.0
    if p.get("bella") is not False:
        out = _empareja(out, mp, *p.get("piel_cuerpo", (0.5, 34.0)))   # brazos, piernas y escote sin manchas
    if p.get("tono"):   # variante de tez: solo donde hay piel
        out = _cambia_tono(out, mp, p["tono"])
    plano = dict(sup=0.5, inf=1.0)
    plano.update(p.get("plano") or {})
    mk_n, relieve = {}, None
    for k, im in mk.items():
        nuc = np.asarray(im) > 0
        if not nuc.any():
            continue
        otras = m_c.copy()
        for k2, im2 in mk.items():
            if k2 != k:
                otras |= np.asarray(im2) > 0
        dil = (np.asarray(im.filter(_Extremo(7))) > 0) & ~(otras & ~nuc)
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
        pl = plano.get(k, 0.0)
        if pl:      # lino nuevo: fuera estampados, costuras, bolsas y desgaste; solo queda la caída grande
            solo = nuc.astype(np.float32)
            ancho = _desenfoca(g * solo, n / 38.0) / np.maximum(_desenfoca(solo, n / 38.0), 0.02)
            medio_ = float(np.median(g[nuc]))
            g = g * (1 - pl) + np.clip(0.86 + (0.55 - 0.4 * pl * (k == "sup")) * (ancho - medio_), 0.55, 1.0) * pl
            g = np.clip(g * 0.95 / max(float(np.median(g[nuc])), 0.3), 0, 1)       # arriba y abajo, la misma claridad
        if p.get("pespuntes", True):
            doblez, punt, cost = _pespuntes(datos, (clase == k) if len(mk) == 2 or p["sup"] != p["inf"] else np.isin(clase, ("sup", "inf")), n)
            g = np.clip(g * (1 - 0.035 * doblez) * (1 - 0.20 * punt) * (1 - 0.22 * cost), 0, 1)
            alto = 0.9 * doblez - 0.9 * punt - 1.2 * cost       # el doblez va encimado; puntada y costura, hundidas
            relieve = alto if relieve is None else np.where(np.abs(alto) > np.abs(relieve), alto, relieve)
        if depura:
            g = np.ones_like(g)
        out[dil] = g[dil][:, None]
        if pl:
            mk_n[k] = np.asarray(im.filter(_Extremo(7)).resize((TEX_N, TEX_N), Image.LANCZOS)).astype(np.float32) / 255.0 * pl
    if p.get("zapato"):     # calzado: cuero o lona del color pedido, conservando su dibujo
        zap = (clase == "cuerpo") & ~datos["piel"] & (datos["zc"] < 0.16) & en_atlas
        if zap.any():
            mz = np.asarray(_mascara(tuv, np.nonzero(zap)[0], n).filter(_Extremo(5))).astype(np.float32) / 255.0
            for k in prendas:                                # donde el desplegado del zapato pisa al de una prenda, manda la prenda
                mz = mz * (np.asarray(mk[k]) == 0)
            out = _tinte_pelo(out, mz, p["zapato"], 0.94).astype(np.float32)
    nrm, rug = _normales(p, "body"), _rugosidad(_brillo(p, "body"))
    for k, w in mk_n.items():       # el relieve de lo planchado: solo ondas grandes (el tejido y la arruga fina los pone el molde)
        gr = np.stack([_desenfoca(nrm[..., i], TEX_N / 60.0) for i in range(3)], -1)
        nrm = nrm * (1 - w[..., None]) + (gr * 0.8 + np.array([0.5, 0.5, 1.0], np.float32) * 0.2) * w[..., None]
        rug = rug * (1 - w) + 0.86 * w
    if p.get("_H"):                                          # cuadritos y surcos: completos en la piel, insinuados bajo la tela
        cine = np.where(clase == "cuerpo", 1.0, np.where(clase == "sup", p.get("cine", 0.42), 0.30))
        dn, hundido = escultura.hornea(datos["co"], datos["tv"], tuv, datos["partes"], np.nonzero(en_atlas)[0], cine, p["_H"], p["sexo"], _cuerpo_de(p), TEX_C)
        nrm[..., :2] += np.asarray(Image.fromarray(dn[..., 0]).resize((TEX_N, TEX_N), Image.BOX))[..., None] * [1, 0] + np.asarray(Image.fromarray(dn[..., 1]).resize((TEX_N, TEX_N), Image.BOX))[..., None] * [0, 1]
        nrm = np.clip(nrm, 0, 1)
        out *= np.asarray(Image.fromarray(hundido).resize((n, n), Image.BICUBIC))[..., None]
    if relieve is not None:
        h_ = np.asarray(Image.fromarray(relieve.astype(np.float32), "F").resize((TEX_N, TEX_N), Image.BOX))
        gy, gx = np.gradient(h_)
        nrm = np.clip(nrm + np.stack([-gx, gy, np.zeros_like(gx)], -1) * 0.42, 0, 1).astype(np.float32)
    if p.get("bella") is not False:
        out = _limpia_orilla(out.astype(np.float32), datos, False)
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
        c = np.asarray(Image.open(cab).convert("RGB").resize((TEX_K, TEX_K), Image.LANCZOS)).astype(np.float32) / 255.0
        bloque = mascara_boca_ojo(datos, c.shape[0])
        m, ref = mascara_pelo(c, bloque)
        if p.get("_arriba") != p["fuente"]:                  # escote de otro avatar: es piel limpia hasta la orilla
            baja = np.array([datos["mats"][i] == "head" for i in datos["mi"]]) & (1 - tuv[:, :, 1].mean(1) > CORTE_CUELLO) & ~caras_boca_ojo(datos)
            baja &= _piel_de_cuello(datos, baja)
            m = m * (1 - _desenfoca(np.asarray(_mascara(tuv, np.nonzero(baja)[0], c.shape[0]).filter(_Extremo(9))).astype(np.float32) / 255.0, 1.0))
        if p.get("tono"):
            yy, xx = rostro._malla(TEX_K)
            # la sombra de barba entra a la máscara de pelo: sin esto la quijada se quedaba con el tono viejo
            piel = np.maximum(1 - m, _caja(xx, yy, (0.33, 0.335, 0.67, 0.50), 0.012)) * (c.max(2) > 0.02) * (bloque < 0.5)
            c = _cambia_tono(c, piel.astype(np.float32), p["tono"])
        bo = np.zeros(len(tuv), bool)
        bo[caras_boca_ojo(datos)] = True
        if "ojo" in datos:
            bo &= ~datos["ojo"]
        if bo.any():                                         # interior de la boca: sombra cálida, no dientes a contraluz
            wb = np.asarray(_mascara(tuv, np.nonzero(bo)[0], c.shape[0])).astype(np.float32)[..., None] / 255 * (1 - (np.asarray(_mascara(tuv, np.nonzero(datos["ojo"])[0], c.shape[0]).filter(_Extremo(9))).astype(np.float32)[..., None] / 255 if "ojo" in datos else 0))
            c = (c * (1 - wb) + np.array([0.22, 0.075, 0.07], np.float32) * wb).astype(np.float32)
        brillo = np.zeros_like(m)
        if p.get("bella") is not False:
            c, m, brillo = embellece_cara(c, m, p, bloque)
            c = _cose_cuello(_limpia_orilla(c, datos, True), out, datos, m)
        if tinte:
            yy, xx = rostro._malla(TEX_K)
            # detrás de la oreja el dibujo es sombra café: con pelo claro también es pelo
            tras = (np.abs(xx - 0.5) > 0.265) * (yy > 0.24) * (yy < 0.44) * (bloque < 0.5)
            for ox, oy, rx, ry in OREJAS:
                tras = tras * (np.hypot((xx - ox) / rx, (yy - oy) / ry) > 0.75)
            tras = np.maximum(tras, (np.abs(xx - 0.5) > 0.272) * (yy > 0.28) * (yy < 0.415) * (bloque < 0.5))
            m = np.maximum(m, tras * _sube(46, 34, 100 * _desenfoca(_lab(c)[..., 0] / 100, 2.0))).astype(np.float32)
            ceja = np.maximum(_caja(xx, yy, (0.34, 0.215, 0.66, 0.275), 0.008), _caja(xx, yy, (0.30, 0.345, 0.70, 0.56), 0.02))              # ceja y barba se tiñen a medias: nunca una mancha negra
            # por pieza del desplegado: en la grande (cara y cuello) las marcas del escote no son pelo; los mechones sueltos son pelo completo
            fc_ = np.nonzero(np.array([datos["mats"][i] == "head" for i in datos["mi"]]))[0]
            isla_ = islas_uv(tuv[fc_])
            grande_ = np.bincount(isla_).argmax()
            boca_ = caras_boca_ojo(datos)
            mp_ = np.asarray(_mascara(tuv, fc_[isla_ == grande_], TEX_K)) > 0
            cerca_ = np.asarray(_mascara(tuv, fc_[isla_ == grande_], TEX_K).filter(_Extremo(9))) > 0
            m = m * (1 - np.maximum(_sube(0.50, 0.54, yy) * (np.abs(xx - 0.5) < 0.30) * mp_, _sube(0.66, 0.69, yy) * cerca_))
            for i_ in range(isla_.max() + 1):
                q_ = fc_[isla_ == i_]
                if i_ == grande_ or boca_[q_].any():
                    continue
                mi_ = np.asarray(_mascara(tuv, q_, TEX_K)) > 0
                if mi_.any() and (m[mi_].mean() > 0.35 or np.median(c[mi_].mean(1)) < 0.30):
                    m = np.where((np.asarray(_mascara(tuv, q_, TEX_K).filter(_Extremo(7))) > 0) & ~cerca_, 1.0, m).astype(np.float32)      # sin derramarse sobre la orilla del escote
            c = _tinte_pelo(c, m * (1 - ceja), tinte, p.get("pelo_fuerza", 1.0), parejo=0.8).astype(np.float32)
            Lz = _lab(c)
            w = np.clip(m * ceja, 0, 1)
            meta_ = _lab(np.array([[int(hexa(tinte).lstrip("#")[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]]))[0]
            Lz += (w * 0.45)[..., None] * np.clip(meta_ - Lz, -22, 12)
            c = np.clip(_lab_a_rgb(Lz), 0, 1).astype(np.float32)
        op_ = textura_de(p, "opacity")                       # cuero cabelludo pintado: mismo tono que las tarjetas de pelo
        if op_:
            yy, xx = rostro._malla(TEX_K)
            cuero = m * (1 - _caja(xx, yy, (0.33, 0.215, 0.67, 0.50), 0.01)) * (yy < 0.45) * (bloque < 0.5)
            q = np.asarray(Image.open(op_).convert("RGBA").resize((512, 512), Image.LANCZOS)).astype(np.float32) / 255
            fi = q[..., 3] > 0.6
            if fi.sum() > 200 and cuero.sum() > 200:
                qr = q[..., :3][fi][None]
                if tinte:
                    qr = _tinte_pelo(qr.copy(), np.ones(qr.shape[:2], np.float32), tinte, p.get("pelo_fuerza", 1.0))
                destino = np.median(_lab(qr)[0], 0)
                Lc = _lab(c)
                an = _desenfoca(Lc[..., 0] / 100 * cuero, TEX_K / 30.0) / np.maximum(_desenfoca(cuero, TEX_K / 30.0), 0.02) * 100
                med = np.array([np.average(Lc[..., k], weights=cuero) for k in range(3)])
                Lc[..., 0] += cuero * (-0.6 * np.clip(an - med[0], -20, 20))
                Lc += cuero[..., None] * 0.75 * np.clip(destino - med, -30, 30)
                c = np.clip(_lab_a_rgb(Lc), 0, 1).astype(np.float32)
        ojo_uv = None
        if "ojo" in datos and datos["ojo"].any():
            q = tuv[datos["ojo"]].reshape(-1, 2)             # el iris va centrado en el disco del ojo
            ojo_uv = ((q[:, 0].max() + q[:, 0].min()) / 2, 1 - (q[:, 1].max() + q[:, 1].min()) / 2, np.ptp(q[:, 0]))
        if p.get("bella") is not False:
            yy, xx = rostro._malla(TEX_K)
            cab_ = (m > 0.85) & (yy < 0.30) & (np.abs(xx - 0.5) > 0.2) & (c.max(2) > 0.02) & (bloque < 0.5)
            tono_ = np.median(_lab(c[cab_][::13][None])[0], 0) if cab_.sum() > 500 else np.array([24.0, 5.0, 8.0])
            c, m = rostro.pinta(c, m, p, bloque, ojo_uv, _lab, _lab_a_rgb, tono_, CAJAS_PIEL)
        relleno("head", Image.fromarray(_a8(c)))
        nrm = _normales(p, "head")
        if p.get("liso") and p.get("bella") is not False:
            nrm = nrm + (np.array([0.5, 0.5, 1.0], np.float32) - nrm) * min(1.0, float(p["liso"]) * 0.8)
        mr = np.zeros((TEX, TEX, 3), np.float32)
        # el cuello bajo y el escote nunca llevan pelo: la sombra de su orilla se tomaba por cabello y brillaba como una raya en el pecho
        fc_ = np.nonzero(np.array([datos["mats"][i] == "head" for i in datos["mi"]]))[0]
        isla_ = islas_uv(tuv[fc_])
        mp_ = np.asarray(_mascara(tuv, fc_[isla_ == np.bincount(isla_).argmax()], TEX_K).filter(_Extremo(9))) > 0
        m = (m * (1 - _sube(0.66, 0.69, rostro._malla(TEX_K)[0]) * mp_)).astype(np.float32)
        mr[..., 0] = np.asarray(Image.fromarray(_a8(m)).resize((TEX, TEX), Image.LANCZOS)).astype(np.float32) / 255.0
        mr[..., 1] = np.asarray(Image.fromarray(_a8(_rugosidad(_brillo(p, "head")))).resize((TEX, TEX), Image.BICUBIC)).astype(np.float32) / 255.0
        mr[..., 2] = np.asarray(Image.fromarray(_a8(brillo)).resize((TEX, TEX), Image.LANCZOS)).astype(np.float32) / 255.0
        p["_cabeza"] = (ojo_uv, c, nrm, mr)                  # se reacomodan y se guardan al final (cierra_cabeza)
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
        t = sal_n = min(TEX, w)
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
        # la orilla de cada mechón trae puntitos brillantes de fábrica (se veían como costuras amarillas): fuera
        med_ = np.asarray(Image.fromarray(_a8(rgb)).filter(ImageFilter.MedianFilter(7))).astype(np.float32) / 255
        k_ = _sube(0.05, 0.10, rgb.mean(2) - med_.mean(2)).astype(np.float32)
        k_ = np.asarray(Image.fromarray(_a8(k_)).filter(_Extremo(3))).astype(np.float32)[..., None] / 255
        rgb = rgb * (1 - k_) + med_ * k_
        # melena pareja: fuera las tarjetas claras u oscuras de más; el dibujo del mechón se queda
        Lp = _lab(rgb.astype(np.float32))
        w_ = np.clip(peso, 0, 1).astype(np.float32)
        ancho = _desenfoca(Lp[..., 0] / 100 * w_, sal_n / 36.0) / np.maximum(_desenfoca(w_, sal_n / 36.0), 0.02) * 100
        medL = float((Lp[..., 0] * w_).sum() / max(w_.sum(), 1e-6))
        Lp[..., 0] -= 0.65 * np.clip(ancho - medL, -25, 25)
        rgb = np.clip(_lab_a_rgb(Lp), 0, 1)
        if tinte:
            rgb = _tinte_pelo(rgb.astype(np.float32), np.clip(peso, 0, 1), tinte, p.get("pelo_fuerza", 1.0), parejo=0.8, todo=True)
        sal = Image.fromarray(_a8(np.concatenate([rgb, al], -1)))
        relleno("opacity", sal)
        fin["pelo"] = _guarda_webp(sal, os.path.join(TMP, pid + "_pelo.webp"), 80)
    return rutas, fin


# ───────────────────────────────── costura: cabeza, prendas, piernas y falda de distintos avatares ─────────────────────────────────
# Todos los avatares de un mismo sexo comparten esqueleto (huesos en la misma posición), la malla base de la
# cabeza y el acomodo del desplegado UV. Por eso una persona se puede armar con piezas de varios:
#   fuente    de quién es la cabeza (cara, ojos, pelo)
#   arriba    de quién son la prenda de arriba, los brazos, las manos y el escote (por omisión, `fuente`)
#   abajo     de quién es el pantalón o la falda con sus zapatos (por omisión, `arriba`)
#   pies      de quién son la pierna desnuda y el zapato (con falda larga o vestido); reemplaza a lo de `abajo`
# Se trabaja en numpy y al final se vuelve a hacer UNA malla con UN atlas de cuerpo (_atlas).
CORTE_CUELLO = 0.56          # altura (v de imagen) del desplegado de la cabeza donde se unen cara y cuello
_DONANTES = {}
FINOS = {"Female_Party_01", "Female_Party_02", "Female_Adult_03", "Female_Adult_17"}     # escotes y tirantes que se recortan (corta_fino)
FUENTE_DE = {"A": "Adults/%s_Adult_", "P": "Adults/%s_Party_", "B": "Professions/Business_%s_", "M": "Professions/Medical_%s_",
             "S": "Professions/Sports_%s_", "W": "Professions/Wood_%s_", "C": "Professions/Police_%s_", "I": "Professions/Pilot_%s_"}


def _fuente(clave, sexo):
    """«A08» → «Adults/Male_Adult_08»; una ruta completa se queda como está."""
    if clave is None or "/" in clave:
        return clave
    return FUENTE_DE[clave[0]] % ("Female" if sexo == "f" else "Male") + clave[1:]


for _p in PERSONAS:
    for _k in ("fuente", "arriba", "abajo", "pies", "pelo"):
        if _p.get(_k):
            _p[_k] = _fuente(_p[_k], _p["sexo"])


def _aplica_pesos(malla, W, nombres):
    malla.vertex_groups.clear()
    for j, n in enumerate(nombres):
        vs = np.nonzero(W[:, j] > 1e-4)[0]
        if len(vs):
            g = malla.vertex_groups.new(name=n)
            for v in vs:
                g.add([int(v)], float(W[v, j]), "REPLACE")


def donante(fuente, extra=None):
    """Lee un avatar de Rocketbox a arreglos de numpy (con su ropa ya clasificada). Se guarda en memoria."""
    extra = extra or {}
    llave = (fuente, repr(sorted((k, repr(v)) for k, v in extra.items() if k in ("tol_piel", "quita_uv"))))
    if llave in _DONANTES:
        return _DONANTES[llave]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    q = dict(fuente=fuente, **{k: extra[k] for k in ("tol_piel",) if k in extra})
    arm, malla = importa_avatar(q)
    triangula(malla.data)
    if extra.get("quita_uv"):
        quita_caras_uv(malla, extra["quita_uv"])
    W, nombres = pesos(malla, arm)
    endereza_caras(malla)
    clase, d = segmenta(q, malla, W, nombres)
    me = malla.data
    nP = len(me.polygons)
    cn = np.zeros(nP * 9, np.float32)
    me.corner_normals.foreach_get("vector", cn)
    mats = np.array(d["mats"], dtype=object)[d["mi"]]
    zi = np.array([ZONAS.index(_zona(n)) for n in nombres])
    baja = W[:, (zi == 4) | (zi == 5)].sum(1)
    # isla principal de la cabeza (cara y cuello): las demás son ojos, boca, pelo suelto, aretes
    tv = d["tv"]
    cab = np.nonzero(mats == "head")[0]
    llaves = np.concatenate([np.round(d["co"][tv[cab]] * 1e5), np.round(d["tuv"][cab] * 4096)], -1).astype(np.int64).reshape(-1, 5)   # misma posición Y mismo UV
    _, inv = np.unique(llaves, axis=0, return_inverse=True)
    t = inv.reshape(-1, 3)
    padre = np.arange(t.max() + 1)

    def raiz(x):
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x
    for a, b, c in t:
        ra = raiz(a)
        padre[raiz(b)] = ra
        padre[raiz(c)] = ra
    r = np.array([raiz(x) for x in t[:, 0]])
    ids, cuenta = np.unique(r, return_counts=True)
    principal = np.zeros(nP, bool)
    principal[cab[r == ids[np.argmax(cuenta)]]] = True
    M = dict(fuente=fuente, co=d["co"].copy(), W=W, nombres=nombres, tv=tv.copy(), tuv=d["tuv"].copy(), cn=cn.reshape(nP, 3, 3).astype(float),
             mat=mats, clase=np.array(clase, dtype=object), piel=d["piel"].copy(), baja=baja[tv].mean(1), principal=principal)
    if fuente.split("/")[-1] in FINOS:
        M = corta_fino(M, zi)
    _DONANTES[llave] = M
    return M


# Gestos que viajan en cada GLB como «morph targets»: nombre → claves ARKit de Rocketbox (<avatar>_facial.fbx) y su peso.
# mira_x y mira_y se calculan aquí (embellece): el globo del ojo girado 12° a su izquierda y hacia arriba.
GESTOS = {
    "parpadeo": {"09": 1.0, "10": 1.0},
    "sonrisa": {"44": 1.0, "45": 1.0, "07": 0.35, "08": 0.35, "28": 0.2, "29": 0.2},
    "cejas": {"03": 0.6, "04": 0.5, "05": 0.5},
    "boca": {"25": 1.0},
}
N_GESTOS = tuple(GESTOS) + ("mira_x", "mira_y")
GRADOS_MIRA = 12.0
# Cara de reposo: media sonrisa con la mejilla apenas arriba y el entrecejo suelto (los pesos negativos quitan ceño).
EXPRESION = {"44": 0.55, "45": 0.55, "28": 0.12, "29": 0.12, "07": 0.16, "08": 0.16, "03": 0.14, "01": -0.25, "02": -0.25, "19": 0.20, "20": 0.20}
_FACIALES = {}


def claves_faciales(fuente):
    """Corrimientos por vértice de las 52 claves ARKit: (posiciones de reposo, {«09»: (n, 3)})."""
    if fuente in _FACIALES:
        return _FACIALES[fuente]
    ruta = os.path.join(ROCKETBOX, "Assets/Avatars", fuente, "Export", fuente.split("/")[-1] + "_facial.fbx")
    if not os.path.exists(ruta):
        print("! sin gestos:", ruta)
        return None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    malla = max((o for o in importa_fbx(ruta) if o.type == "MESH"), key=lambda o: len(o.data.polygons))
    M = np.array(malla.matrix_world)

    def lee(bloque):
        a = np.zeros(len(bloque.data) * 3)
        bloque.data.foreach_get("co", a)
        return a.reshape(-1, 3) @ M[:3, :3].T
    ks = malla.data.shape_keys.key_blocks
    base = lee(ks[0])
    _FACIALES[fuente] = (base + M[:3, 3], {k.name[3:5]: lee(k) - base for k in ks if k.name.startswith("AK_")})
    return _FACIALES[fuente]


def con_gestos(A, p):
    """Copia del donante de la cabeza con la cara de reposo ya puesta y los corrimientos de cada gesto en «G» (n, gestos, 3)."""
    A = dict(A)
    A["G"] = np.zeros((len(A["co"]), len(N_GESTOS), 3))
    cf = claves_faciales(A["fuente"])
    if cf is None:
        return A
    base, D = cf
    donde = {tuple(k): i for i, k in enumerate(np.round(base * 1e5).astype(np.int64))}
    i = np.array([donde.get(tuple(k), -1) for k in np.round(A["co"] * 1e5).astype(np.int64)])
    v = i >= 0
    ex = dict(EXPRESION)
    ex.update(p.get("expresion") or {})
    suma = lambda que: sum(D[k][i[v]] * w for k, w in que.items())
    A["co"] = A["co"].copy()
    A["co"][v] += suma(ex)
    for j, k in enumerate(GESTOS):
        A["G"][v, j] = suma(GESTOS[k])
    A["G"][v, 0] -= suma({k: w for k, w in ex.items() if k in ("19", "20")})      # lo que el párpado ya bajó
    return A


def _sin_islas(phi, n, minimo=0.004):
    """Un collar o un dije pintado sobre la piel no es tela: los islotes chicos de «tela» (phi < 0) pasan a piel."""
    e = np.where(phi[::2, ::2] < 0, np.arange(1, (n // 2) ** 2 + 1).reshape(n // 2, n // 2), 0)
    for _ in range(4000):                                    # etiqueta máxima por vecindad, barriendo en las cuatro direcciones
        q = e.copy()
        for eje, inv in ((0, 1), (0, -1), (1, 1), (1, -1)):
            v = np.swapaxes(q, 0, eje)[::inv]
            for i in range(1, len(v)):
                v[i] = np.where(v[i] > 0, np.maximum(v[i], v[i - 1]), 0)
        if (q == e).all():
            break
        e = q
    ids, cu = np.unique(e, return_counts=True)
    chicas = ids[(cu < minimo * e.size) & (ids > 0)]
    m = _desenfoca(np.isin(e, chicas).repeat(2, 0).repeat(2, 1).astype(np.float32), 2.0)
    return np.where(m > 0.05, np.maximum(phi, 0.5), phi)


def corta_fino(M, zi):
    """Tirantes, escotes y sisas vienen pintados en la textura y la malla gruesa los partía en picos. Las caras
    por donde pasa la orilla se subdividen y se cortan justo sobre la línea que separa la piel de la tela."""
    n = 1024
    img = _desenfoca_rgb(np.asarray(Image.open(textura_de(dict(fuente=M["fuente"]), "body")).convert("RGB").resize((n, n), Image.LANCZOS)).astype(np.float32) / 255, 0.8)
    L = _lab(img)
    tv, W = M["tv"], M["W"]
    F = np.stack([W[:, zi == k].sum(1) for k in range(7)], 1)[tv].mean(1)
    cuerpo = M["mat"] == "body"
    m = np.asarray(_mascara(M["tuv"], np.nonzero(cuerpo & (F[:, 0] > 0.8))[0], n)) > 0
    ref = np.median(L[m], 0) if m.sum() > 50 else np.array([65., 15., 20.])
    mp = np.asarray(_mascara(M["tuv"], np.nonzero(cuerpo & M["piel"] & (F[:, 0] < 0.2) & (M["co"][tv].mean(1)[:, 2] > 1.0))[0], n)) > 0
    if mp.sum() > 200:
        ref = np.median(L[mp], 0)
    dist = np.hypot(np.hypot(L[..., 1] - ref[1], L[..., 2] - ref[2]) / 11.0, np.maximum(np.abs(L[..., 0] - ref[0]) - 6, 0) / 17.0)
    phi = _desenfoca(np.clip(1.5 - dist, 0, 1).astype(np.float32), 1.0) - 0.5          # > 0 piel, < 0 tela
    phi = _sin_islas(phi, n)
    gy_, gx_ = np.gradient(_desenfoca((phi + 0.5).astype(np.float32), 2.0))
    val = lambda uv: phi[np.clip(((1 - uv[..., 1] % 1.0) * n).astype(int), 0, n - 1), np.clip((uv[..., 0] % 1.0 * n).astype(int), 0, n - 1)]
    g = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6.0
    P = val(np.einsum("sk,fkc->fsc", g, M["tuv"]))
    parte = (P > 0).mean(1)
    mixta = cuerpo & (M["clase"] != "inf") & (parte > 0.04) & (parte < 0.96) & (F[:, 0] < 0.3) & (F[:, 2] + F[:, 1] + F[:, 6] > 0.6) & (M["co"][tv].mean(1)[:, 2] > 1.12)
    # solo cerca de la orilla real: alguna cara de la otra clase toca sus vértices
    _, inv = np.unique(np.round(M["co"] * 1e4).astype(np.int64), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    vp, vt = np.zeros(inv.max() + 1, bool), np.zeros(inv.max() + 1, bool)
    vp[inv[tv[M["piel"]]]] = True
    vt[inv[tv[M["clase"] == "sup"]]] = True
    mixta &= (vp & vt)[inv[tv]].any(1)
    if not mixta.any() or mixta.sum() > 260:
        return M
    co, Wn = [M["co"]], [W]
    nuevos, memo = {k: [] for k in ("tv", "tuv", "cn", "mat", "clase", "piel", "baja", "principal")}, {}
    total = [len(M["co"])]

    def vert(f, b):
        q = b @ M["co"][tv[f]]
        ll = tuple(np.round(np.concatenate([q * 1e5, (b @ M["tuv"][f]) * 8192])).astype(int))
        if ll not in memo:
            memo[ll] = total[0]
            total[0] += 1
            co.append(q[None])
            Wn.append((b @ W[tv[f]])[None])
        return memo[ll]

    def pon(f, B, piel):
        nuevos["tv"].append([vert(f, b) for b in B])
        uv = np.array(B) @ M["tuv"][f]                       # en la orilla, la muestra se corre unos texeles hacia su lado: ni ribete claro en la piel ni piel en la tela
        for k in range(3):
            if abs(val(uv[k])) < 0.30:
                x, y = int(uv[k, 0] % 1.0 * n) % n, int((1 - uv[k, 1] % 1.0) * n) % n
                gr = np.array([gx_[y, x], -gy_[y, x]])
                uv[k] += gr / max(np.linalg.norm(gr), 1e-6) * (4.0 / n) * (1 if piel else -1)
        nuevos["tuv"].append(uv)
        c = np.array(B) @ M["cn"][f]
        nuevos["cn"].append(c / np.linalg.norm(c, axis=1, keepdims=True))
        nuevos["mat"].append("body"), nuevos["clase"].append("cuerpo" if piel else "sup"), nuevos["piel"].append(piel)
        nuevos["baja"].append(M["baja"][f]), nuevos["principal"].append(False)

    def corta(f, B, nivel):
        s_ = val(g @ (np.array(B) @ M["tuv"][f]))
        fr = float((s_ > 0).mean())
        if fr < 0.03 or fr > 0.97:
            return pon(f, B, fr > 0.5)
        if nivel:
            a, b, c = B
            ab, bc, ca = (a + b) / 2, (b + c) / 2, (c + a) / 2
            for q in ((a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)):
                corta(f, q, nivel - 1)
            return
        v = val(np.array(B) @ M["tuv"][f])
        d = v > 0
        if d.all() or not d.any():
            return pon(f, B, bool(d[0]) if 0.25 < fr < 0.75 else fr > 0.5)
        k = int(np.nonzero(d == (d.sum() == 1))[0][0])       # el vértice que está solo
        a, b, c = B[k], B[(k + 1) % 3], B[(k + 2) % 3]
        va, vb, vc = v[k], v[(k + 1) % 3], v[(k + 2) % 3]
        p1 = a + (b - a) * float(np.clip(va / (va - vb), 0.08, 0.92))
        p2 = a + (c - a) * float(np.clip(va / (va - vc), 0.08, 0.92))
        pon(f, (a, p1, p2), bool(d[k]))
        pon(f, (p1, b, c), not d[k])
        pon(f, (p1, c, p2), not d[k])
    I = np.eye(3)
    for f in np.nonzero(mixta)[0]:
        lado = np.linalg.norm(M["co"][tv[f]] - np.roll(M["co"][tv[f]], 1, 0), axis=1).max()
        corta(f, (I[0], I[1], I[2]), 2 if lado > 0.05 else 1 if lado > 0.022 else 0)
    M["co"], M["W"] = np.concatenate(co), np.concatenate(Wn)
    for k, v in nuevos.items():
        v = np.array(v, dtype=M[k].dtype)
        M[k] = np.concatenate([M[k][~mixta], v.reshape((len(v),) + M[k].shape[1:])])
    return _cierra_t(M, np.unique(np.array(nuevos["tv"]).ravel()))


def _cierra_t(M, vs):
    """Las caras vecinas de las recortadas se parten en los mismos puntos de la arista: sin esto quedaban
    vértices «en T» y al mover los huesos se abrían rendijas finas por donde se veía el fondo."""
    P = M["co"][vs]
    _, u = np.unique(np.round(P * 1e6).astype(np.int64), axis=0, return_index=True)
    vs, P = vs[u], P[u]
    cerca = (M["mat"] == "body") & (M["co"][M["tv"]].max(1) >= P.min(0) - 1e-3).all(1) & (M["co"][M["tv"]].min(1) <= P.max(0) + 1e-3).all(1)
    sale, co, Wn, total = {k: [] for k in ("tv", "tuv", "cn")}, [M["co"]], [M["W"]], len(M["co"])
    de = []
    for f in range(len(M["tv"])):
        pila = [(tuple(M["tv"][f]), M["tuv"][f], M["cn"][f])]
        hechas = 0
        while pila:
            t, uv, cn = pila.pop()
            q = np.concatenate(co)[list(t)] if hechas else M["co"][list(t)]
            corte = None
            if cerca[f] and hechas < 40:
                for i in range(3):
                    a, d = q[i], q[(i + 1) % 3] - q[i]
                    L2 = d @ d
                    if L2 < 1e-10:
                        continue
                    s_ = (P - a) @ d / L2
                    ok = (s_ > 0.004) & (s_ < 0.996) & (((P - a - s_[:, None] * d) ** 2).sum(1) < 4e-11)
                    if ok.any():
                        k = np.nonzero(ok)[0][np.argmin(np.abs(s_[ok] - 0.5))]
                        corte = (i, float(s_[k]), k)
                        break
            if corte is None:
                sale["tv"].append(t), sale["tuv"].append(uv), sale["cn"].append(cn), de.append(f)
                continue
            i, w, k = corte
            j, h = (i + 1) % 3, (i + 2) % 3
            W2 = np.concatenate(Wn) if hechas else M["W"]
            co.append(P[k][None]), Wn.append((W2[t[i]] * (1 - w) + W2[t[j]] * w)[None])
            v, total = total, total + 1
            uq, cq = uv[i] * (1 - w) + uv[j] * w, cn[i] * (1 - w) + cn[j] * w
            hechas += 1
            pila.append(((t[i], v, t[h]), np.array([uv[i], uq, uv[h]]), np.array([cn[i], cq, cn[h]])))
            pila.append(((v, t[j], t[h]), np.array([uq, uv[j], uv[h]]), np.array([cq, cn[j], cn[h]])))
        if hechas:                                           # se compacta para que M["co"] siga siendo la referencia
            M["co"], M["W"] = np.concatenate(co), np.concatenate(Wn)
            co, Wn = [M["co"]], [M["W"]]
    de = np.array(de)
    for k in ("mat", "clase", "piel", "baja", "principal"):
        M[k] = M[k][de]
    for k in ("tv", "tuv", "cn"):
        M[k] = np.array(sale[k])
    return M


def _toma(M, sel):
    """Submalla con las caras `sel` (vértices compactados)."""
    f = np.nonzero(sel)[0]
    vs, inv = np.unique(M["tv"][f], return_inverse=True)
    return dict(**({"G": M["G"][vs].copy()} if "G" in M else {}), co=M["co"][vs].copy(), W=M["W"][vs].copy(), tv=inv.reshape(-1, 3), tuv=M["tuv"][f].copy(), cn=M["cn"][f].copy(),
                mat=M["mat"][f].copy(), clase=M["clase"][f].copy(), piel=M["piel"][f].copy(), nombres=M["nombres"])


def _junta(partes):
    n = 0
    tv = []
    for q in partes:
        tv.append(q["tv"] + n)
        n += len(q["co"])
    R = {k: np.concatenate([q[k] for q in partes]) for k in ("co", "W", "tuv", "cn", "mat", "clase", "piel")}
    R["tv"] = np.concatenate(tv)
    R["G"] = np.concatenate([q["G"] if "G" in q else np.zeros((len(q["co"]), len(N_GESTOS), 3)) for q in partes])
    R["nombres"] = partes[0]["nombres"]
    return R


def _uv_a_punto(M, sel):
    """Función UV → punto de la superficie de las caras `sel` (rejilla de búsqueda + baricéntricas)."""
    from mathutils.bvhtree import BVHTree
    f = np.nonzero(sel)[0]
    uv, tri, nor = M["tuv"][f], M["co"][M["tv"][f]], M["cn"][f]
    vs = [Vector((float(u), float(v), 0.0)) for u, v in uv.reshape(-1, 2)]
    arbol = BVHTree.FromPolygons(vs, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(f))])

    def busca(q, lejos=0.02):
        loc, _, i, dist = arbol.find_nearest(Vector((float(q[0]), float(q[1]), 0.0)))
        if loc is None or dist > lejos:
            return None
        a, b, c = uv[i]
        T = np.array([b - a, c - a]).T
        det = np.linalg.det(T)
        s, t_ = np.linalg.solve(T, np.array(loc[:2]) - a) if abs(det) > 1e-12 else (1 / 3, 1 / 3)
        k = np.array([1 - s - t_, s, t_])
        return k @ tri[i], k @ nor[i]
    return busca


def _escote_suelto(M, v, cuello):
    """Caras de la cabeza que están en otra isla del desplegado pero son escote: tocan al cuello y quedan abajo."""
    _, kp = np.unique(np.round(M["co"] * 1e4).astype(np.int64), axis=0, return_inverse=True)
    kt = kp.reshape(-1)[M["tv"]]
    extra = np.zeros(len(kt), bool)
    if not cuello.any():
        return extra
    cand = (M["mat"] == "head") & ~M["principal"] & (v >= CORTE_CUELLO) & (M["co"][M["tv"]][:, :, 2].max(1) < M["co"][M["tv"][cuello]][:, :, 2].max() - 0.02)
    toca_ = np.zeros(kt.max() + 1, bool)
    toca_[kt[cuello]] = True
    for _ in range(12):
        q = cand & ~extra & (toca_[kt].sum(1) >= 2)
        if not q.any():
            break
        extra |= q
        toca_[kt[q]] = True
    return extra


def _hombro_suelto(M):
    """Trozos de hombro del avatar que presta la cara, en su propia isla del desplegado: anchos, abajo del cuello y sin llegar a la
    espalda (eso ya sería melena)."""
    res = np.zeros(len(M["tv"]), bool)
    fs = np.nonzero((M["mat"] == "head") & ~M["principal"])[0]
    if not len(fs):
        return res
    isla = islas_uv(M["tuv"][fs])
    for i in range(isla.max() + 1):
        q = fs[isla == i]
        c = M["co"][np.unique(M["tv"][q])]
        res[q] = c[:, 2].max() < 1.50 and c[:, 2].min() > 1.38 and c[:, 1].max() < 0.135 and np.abs(c[:, 0]).max() > 0.09
    return res


def _pega_cabeza(A, B, solape=0.03):
    """Cara, ojos y pelo de A sobre el cuello y el escote de B. La zona del cuello de A se lleva suavemente a
    la superficie de B para que la unión no se vea."""
    vA = 1 - A["tuv"][:, :, 1].mean(1)
    vB = 1 - B["tuv"][:, :, 1].mean(1)
    arriba = ((A["mat"] == "head") & (~A["principal"] | (vA < CORTE_CUELLO))) | (A["mat"] == "opacity")
    cuello = B["principal"] & (vB >= CORTE_CUELLO - (0 if A is B else solape))
    if A is not B:                                           # hay escotes con un trozo en otra isla del desplegado: también es cuello
        extra = _escote_suelto(B, vB, cuello)
        arriba = arriba & ~_hombro_suelto(A)                 # y el de A se queda fuera, igual que su cuello
        B["cuello_extra"] = extra
        print("   escote en otra isla:", int(extra.sum()), "caras") if extra.any() else None
        cuello = cuello | extra
    if A is B:
        return _toma(A, arriba), _toma(B, cuello)
    qa = _toma(A, arriba)
    busca = _uv_a_punto(B, B["principal"] & (vB > 0.36) & (vB < 0.70))
    pr = A["principal"][np.nonzero(arriba)[0]]
    hecho = {}
    for f in np.nonzero(pr)[0]:
        for k in range(3):
            i = qa["tv"][f, k]
            v = 1 - qa["tuv"][f, k, 1]
            if v > 0.47 and i not in hecho:
                hecho[i] = (qa["tuv"][f, k], v)
    for i, (uv, v) in hecho.items():
        h = busca(uv)
        if h is not None and np.linalg.norm(h[0] - qa["co"][i]) < 0.05:
            w = float(_sube(0.47, 0.545, v))
            qa["co"][i] += w * (h[0] - qa["co"][i])
            hecho[i] = (w, h[1])
        else:
            hecho[i] = (0.0, np.zeros(3))
    for f in np.nonzero(pr)[0]:
        for k in range(3):
            w, nb = hecho.get(qa["tv"][f, k], (0.0, None))
            if w > 0:
                q = qa["cn"][f, k] * (1 - w) + nb * w
                qa["cn"][f, k] = q / max(np.linalg.norm(q), 1e-9)
    # el cuello sube un poco por debajo de la cara (2 mm adentro): ninguna rendija aunque las mallas no coincidan
    qb = _toma(B, cuello)
    vv = np.zeros(len(qb["co"]))
    nn = np.zeros_like(qb["co"])
    for k in range(3):
        vv[qb["tv"][:, k]] = 1 - qb["tuv"][:, k, 1]
        nn[qb["tv"][:, k]] = qb["cn"][:, k]
    qb["co"] -= nn * (0.0020 * (1 - _sube(CORTE_CUELLO - 0.004, CORTE_CUELLO + 0.012, vv)))[:, None]
    return qa, qb


def _normales_de(co, tv, llave=1e-4):
    """Normales suaves por esquina, soldando vértices coincidentes."""
    _, inv = np.unique(np.round(co / llave).astype(np.int64), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    fn = np.cross(co[tv[:, 1]] - co[tv[:, 0]], co[tv[:, 2]] - co[tv[:, 0]])
    N = np.zeros((inv.max() + 1, 3))
    for k in range(3):
        np.add.at(N, inv[tv[:, k]], fn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    return N[inv[tv]]


def _suaviza1(a, s, vuelta=False, eje=0):
    """Gaussiana 1D sobre un eje (con vuelta en el ángulo)."""
    r = max(1, int(3 * s))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / s) ** 2)
    k /= k.sum()
    b = np.concatenate([np.take(a, range(-r, 0), eje), a, np.take(a, range(0, r), eje)], eje) if vuelta else np.concatenate(
        [np.repeat(np.take(a, [0], eje), r, eje), a, np.repeat(np.take(a, [-1], eje), r, eje)], eje)
    return np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), eje, b)


def plancha(M, sel, huesos, ancho=1.0, fuerza=0.92, tobillo=None, zapato=None):
    """Pantalón recto de lino a partir de uno de mezclilla: cada pierna se vuelve un tubo liso (fuera
    arrugas marcadas, rodillas vencidas y bolsas cargo), con caída recta de la rodilla al dobladillo."""
    vs = np.unique(M["tv"][sel])
    co = M["co"]
    zt = huesos["muslo"][2] - 0.10                       # entrepierna: más arriba solo se suaviza
    zr = huesos["pierna"][2]
    zmin = co[vs][:, 2].min()
    NT, NZ = 28, 26
    for s in (1, -1):
        v = vs[(co[vs, 0] * s > 0) & (co[vs, 2] < zt + 0.06)]
        if len(v) < 30:
            continue
        z = co[v, 2]
        zg = np.linspace(zmin, zt - 0.03, NZ)       # arriba del tiro ya es cadera: no entra a la medida
        # eje de la pierna: centro de cada rebanada
        cx, cy = np.zeros(NZ), np.zeros(NZ)
        for i, z0 in enumerate(zg):
            w = np.exp(-0.5 * ((z - z0) / 0.03) ** 2)
            m = w > 0.2
            if m.sum() < 4:
                m = np.argsort(-w)[:8]
            q = co[v[m]]
            cx[i], cy[i] = (q[:, 0].max() + q[:, 0].min()) / 2, (q[:, 1].max() + q[:, 1].min()) / 2
        cx, cy = _suaviza1(cx, 3.0), _suaviza1(cy, 3.0)
        dx, dy = co[v, 0] - np.interp(z, zg, cx), co[v, 1] - np.interp(z, zg, cy)
        th, r = np.arctan2(dy, dx), np.hypot(dx, dy)
        G = np.zeros((NZ, NT))
        for i, z0 in enumerate(zg):
            for j in range(NT):
                t0 = -math.pi + 2 * math.pi * (j + 0.5) / NT
                dt = np.angle(np.exp(1j * (th - t0)))
                w = np.exp(-0.5 * ((z - z0) / 0.035) ** 2 - 0.5 * (dt / 0.30) ** 2) + 1e-9
                G[i, j] = (w * r).sum() / w.sum()
        G = _suaviza1(_suaviza1(G, 1.6, True, 1), 1.8, False, 0)
        G0 = G
        # caída recta: de la rodilla para abajo no se angosta más que el perfil pedido
        ir = int(np.argmin(np.abs(zg - zr)))
        baja = np.clip((zr - zg) / max(zr - zmin, 1e-3), 0, 1)
        fin = (tobillo if tobillo is not None else 0.93)
        recto = G[ir][None, :] * (1 + (fin - 1) * baja[:, None])
        G = np.where(zg[:, None] < zr, np.maximum(G, recto) if tobillo is None else recto, G)
        G = _suaviza1(G, 1.5, False, 0) * (1 + (ancho - 1) * _sube(0, 1, np.clip((zt + 0.02 - zg) / 0.25, 0, 1)))[:, None]
        if zapato is not None:                               # la bastilla no se cierra más que el zapato que cubre
            suyos = zapato["vs"][zapato["co"][zapato["vs"], 0] * s > 0]
            q = zapato["co"][suyos]
            dq = q[:, :2] - np.stack([np.interp(q[:, 2], zg, cx), np.interp(q[:, 2], zg, cy)], 1)
            tq, rq = np.arctan2(dq[:, 1], dq[:, 0]), np.hypot(dq[:, 0], dq[:, 1])
            Z_ = np.zeros((NZ, NT))
            for i, z0 in enumerate(zg[:9]):
                for j in range(NT):
                    m = (np.abs(q[:, 2] - z0) < 0.03) & (np.abs(np.angle(np.exp(1j * (tq + math.pi - 2 * math.pi * (j + 0.5) / NT)))) < 0.30)
                    Z_[i, j] = rq[m].max() + 0.007 if m.any() else 0
            G = np.maximum(G, np.minimum(Z_, G0 * 0.90))
            G[:10] = _suaviza1(G[:10], 0.8, True, 1)
        fi = np.clip((z - zg[0]) / (zg[1] - zg[0]), 0, NZ - 1.001)
        fj = (th + math.pi) / (2 * math.pi) * NT - 0.5
        i0, j0 = fi.astype(int), np.floor(fj).astype(int)
        ti, tj = fi - i0, fj - j0
        g = lambda i, j: G[np.clip(i, 0, NZ - 1), j % NT]
        rn = (g(i0, j0) * (1 - ti) * (1 - tj) + g(i0 + 1, j0) * ti * (1 - tj) + g(i0, j0 + 1) * (1 - ti) * tj + g(i0 + 1, j0 + 1) * ti * tj)
        w = fuerza * (1 - _sube(zt - 0.16, zt + 0.05, z))
        # el doblez de adentro del dobladillo y las bolsas interiores (radio mucho menor) no se tocan
        w = np.where(r < rn * 0.45, 0, w)
        k = 1 + w * (rn / np.maximum(r, 1e-4) - 1)
        co[v, 0] += dx * (k - 1)
        co[v, 1] += dy * (k - 1)
        if zapato is not None and len(suyos):                # y la caña del zapato que queda adentro se mete: no asoma por la tela
            fuera_ = r > rn * 0.6
            zb = np.array([np.min(z[fuera_ & (np.abs(np.angle(np.exp(1j * (th - a)))) < 0.28)], initial=9.0) for a in tq])
            fi = np.clip((q[:, 2] - zg[0]) / (zg[1] - zg[0]), 0, NZ - 1.001)
            fj = (tq + math.pi) / (2 * math.pi) * NT - 0.5
            i0, j0 = fi.astype(int), np.floor(fj).astype(int)
            lim = np.minimum.reduce([g(i0 + a, j0 + b) for a in (0, 1) for b in (0, 1)]) - 0.016
            kq = np.where((q[:, 2] > zb - 0.018) & (rq > lim), lim / np.maximum(rq, 1e-4), 1.0)
            zapato["co"][suyos, :2] += dq * (kq - 1)[:, None]
    # cadera: suavizado laplaciano corto (bolsas, bragueta)
    _laplace(M, sel, vs[co[vs, 2] > zt - 0.16], 8, 0.5, -0.53)
    M["cn"][sel] = _normales_de(co, M["tv"][sel])


def _laplace(M, sel, vs, veces=5, k=0.5, infla=0.0):
    """Suaviza los vértices `vs` con sus vecinos por las caras `sel` (soldando coincidentes; el borde no se mueve).
    Con `infla` (< 0) alterna un paso inverso (Taubin): quita arrugas sin adelgazar la pieza."""
    co, tv = M["co"], M["tv"][sel]
    _, inv = np.unique(np.round(co / 1e-4).astype(np.int64), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    t = inv[tv]
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    e.sort(1)
    e, n_e = np.unique(e, axis=0, return_counts=True)
    borde = np.unique(e[n_e == 1])
    N = inv.max() + 1
    P = np.zeros((N, 3))
    P[inv] = co
    mueve = np.zeros(N, bool)
    mueve[inv[vs]] = True
    mueve[borde] = False
    for k in [k, infla] * veces if infla else [k] * veces:
        S, c = np.zeros((N, 3)), np.zeros(N)
        np.add.at(S, e[:, 0], P[e[:, 1]])
        np.add.at(S, e[:, 1], P[e[:, 0]])
        np.add.at(c, e[:, 0], 1)
        np.add.at(c, e[:, 1], 1)
        m = mueve & (c > 0)
        P[m] += k * (S[m] / c[m, None] - P[m])
    tocados = np.unique(tv)
    co[tocados] = P[inv[tocados]]


def _contorno(co, tv, z, n, cy):
    """Radio exterior por ángulo (n) de una malla cortada a la altura z, alrededor de (0, cy)."""
    P = co[tv]
    zs = P[:, :, 2]
    m = (zs.min(1) <= z) & (zs.max(1) >= z)
    P = P[m]
    segs = []
    for t in P:
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            za, zb = t[a, 2], t[b, 2]
            if (za - z) * (zb - z) <= 0 and za != zb:
                q = t[a] + (t[b] - t[a]) * (z - za) / (zb - za)
                pts.append(q[:2])
        if len(pts) >= 2:
            for s in np.linspace(0, 1, 4):
                segs.append(pts[0] + (pts[1] - pts[0]) * s)
    if len(segs) < 6:
        return None
    q = np.array(segs) - np.array([0.0, cy])
    th = 2 * math.pi * np.arange(n) / n
    # función soporte de la envolvente convexa → radio de la envolvente
    d = np.stack([np.cos(th), np.sin(th)], 1)
    h = (q @ d.T).max(0)
    cosd = np.maximum(np.cos(th[:, None] - th[None, :]), 1e-3)
    R = np.where(np.cos(th[:, None] - th[None, :]) > 0.05, h[None, :] / cosd, 9).min(1)
    return R


def entalla(M, base, huesos, brazos, sexo, holgado=1.0):
    """Acerca la prenda de arriba al cuerpo. `base` es un cuerpo atlético del mismo esqueleto con ropa pegada: en cada
    altura se compara la envolvente de la tela con la suya y del sobrante se deja sólo una parte (menos en la cintura,
    más en el pecho); las mangas, igual, alrededor del hueso. Todo se escala junto (tela, camiseta y escote), así que
    ninguna capa atraviesa a otra. Devuelve la función que aplica lo mismo a otras piezas (cuello, pretina)."""
    n, cy = 48, huesos["pelvis"][1]
    zp, zc = huesos["pelvis"][2], huesos["brazo"][2]
    wb = M["W"][:, brazos].sum(1)
    t = M["tv"][(M["mat"] == "body") & (wb[M["tv"]].mean(1) < 0.3)]
    zs = np.linspace(max(M["co"][t][:, :, 2].min() + 0.01, zp - 0.20), zc - 0.06, 26)
    R = [_contorno(M["co"], t, z, n, cy) for z in zs]
    Q = [_contorno(base["co"], base["tv"], z, n, cy) for z in zs]
    ok = [a is not None and b is not None for a, b in zip(R, Q)]
    zs = zs[ok]
    R, Q = (np.array([a for a, o in zip(q, ok) if o]) for q in (R, Q))
    u = (zs - zp) / (zc - zp)                                                # 0 pelvis … 1 hombro
    queda = np.interp(u, [-0.4, 0.05, 0.30, 0.55, 0.80, 1.0], [0.20, 0.14, 0.08, 0.22, 0.50, 0.85] if sexo == "m" else [0.25, 0.16, 0.08, 0.30, 0.65, 1.0])
    meta = Q + (np.interp(u, [0.0, 0.3, 0.6], [0.0, -0.010, 0.004]) if sexo == "m" else np.interp(u, [0.0, 0.3, 0.6], [0.004, 0.0, 0.006]))[:, None] + np.clip(queda * holgado, 0, 1)[:, None] * np.maximum(R - Q, 0)
    k = np.clip(meta / np.maximum(R, 1e-3), 0.70, 1.0)
    k = _suaviza1(_suaviza1(k, 2.0, True, 1), 1.6, False, 0)
    k = 1 - (1 - k) * _sube(zs[-1] + 0.01, zs[-1] - 0.10, zs)[:, None]      # al hombro llega sin tocarlo

    def torso(co, W):
        th = (np.arctan2(co[:, 1] - cy, co[:, 0]) % (2 * math.pi)) / (2 * math.pi) * n
        j = np.floor(th).astype(int)
        f = th - j
        zi = np.clip((co[:, 2] - zs[0]) / (zs[1] - zs[0]), 0, len(zs) - 1.001)
        i = zi.astype(int)
        g = zi - i
        q = ((k[i, j % n] * (1 - f) + k[i, (j + 1) % n] * f) * (1 - g) + (k[i + 1, j % n] * (1 - f) + k[i + 1, (j + 1) % n] * f) * g)
        q = np.where(co[:, 2] > zs[-1], 1.0, q)
        q = 1 - (1 - q) * np.clip(1 - 1.4 * W[:, brazos].sum(1), 0, 1)
        co[:, 0] *= q
        co[:, 1] = cy + (co[:, 1] - cy) * q
    torso(M["co"], M["W"])
    # mangas: por estaciones a lo largo del brazo
    sup = np.zeros(len(M["co"]), bool)
    sup[np.unique(M["tv"][(M["clase"] == "sup") & (M["mat"] == "body")])] = True
    piel = np.zeros(len(M["co"]), bool)
    piel[np.unique(M["tv"][M["piel"] & (M["mat"] == "body")])] = True
    for s in (1, -1):
        P = [huesos[q] * [s, 1, 1] for q in ("brazo", "antebrazo", "mano")]
        L = [np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[2] - P[1])]

        def eje(co):
            """(posición a lo largo, vector radial) respecto al hueso más cercano de los dos"""
            a = []
            for q in (0, 1):
                d = (P[q + 1] - P[q]) / L[q]
                l_ = (co - P[q]) @ d
                r_ = co - P[q] - np.clip(l_, 0, L[q])[:, None] * d
                a.append((l_ + (L[0] if q else 0), r_ - (r_ @ d)[:, None] * d, np.linalg.norm(r_, axis=1)))
            m = (a[1][2] < a[0][2])
            return np.where(m, a[1][0], a[0][0]), np.where(m[:, None], a[1][1], a[0][1])
        mio = (M["co"][:, 0] * s > 0) & (wb > 0.5)
        suyo = (base["co"][:, 0] * s > 0) & (base["W"][:, brazos].sum(1) > 0.5) & (base["cuerpo"])
        la, ra = eje(M["co"])
        lb, rb = eje(base["co"])
        ra_, rb_ = np.linalg.norm(ra, axis=1), np.linalg.norm(rb, axis=1)
        est = np.linspace(0.06, L[0] + L[1] - 0.03, 18)
        kk = np.ones(len(est))
        manga = mio & sup
        fin = np.percentile(la[manga], 98) if manga.sum() > 12 else 0
        for i, e in enumerate(est):
            m1, m2 = manga & (np.abs(la - e) < 0.045), suyo & (np.abs(lb - e) < 0.045)
            if m1.sum() < 5 or m2.sum() < 5 or e > fin + 0.03:
                kk[i] = np.nan
                continue
            r1, r2 = np.percentile(ra_[m1], 80), np.percentile(rb_[m2], 80)
            m3 = mio & piel & ~sup & (np.abs(la - e) < 0.09)
            if m3.sum() > 4:
                r2 = max(r2, ra_[m3 & (np.abs(la - e) < 0.09)].max() + 0.003)
            kk[i] = np.clip((r2 + 0.006 + 0.22 * holgado * max(r1 - r2, 0)) / r1, 0.68, 1.0)
        if np.isnan(kk).all():
            continue
        kk = np.interp(est, est[~np.isnan(kk)], kk[~np.isnan(kk)])
        kk = _suaviza1(kk, 1.2, False, 0)
        q = np.interp(la, est, kk)
        q = 1 - (1 - q) * _sube(0.03, 0.13, la) * _sube(0.5, 0.85, wb)
        v = manga
        M["co"][v] += ra[v] * (q[v] - 1)[:, None]
    print("   entalle: cintura %.0f → %.0f mm de ancho medio" % tuple(2000 * np.array([R[np.argmin(np.abs(u - 0.3))].mean(), (R * k)[np.argmin(np.abs(u - 0.3))].mean()])))
    return torso


def falda(M, p, huesos, base, S_uv):
    """Falda o cuerpo bajo de vestido, con caída: un tubo de tela que nace en la cintura, libra la cadera y las
    piernas de `base` (un cuerpo del mismo esqueleto) y se abre en pliegues hacia el dobladillo. La blusa se fija
    por dentro. Hereda pesos de pelvis, muslos y pantorrillas para acompañar el paso y las poses sentadas.
    f: cintura (sobre la pelvis), largo (altura del dobladillo sobre el piso), vuelo, pliegue (m), ondas."""
    f = dict(cintura=0.165, largo=0.14, vuelo=0.115, pliegue=0.026, ondas=(6, 9), lados=48)
    f.update(p["falda"])
    n, F = f["lados"], 4
    N = n * F
    cy, zp = huesos["pelvis"][1], huesos["pelvis"][2]
    azar = np.random.RandomState(sum(ord(c) for c in p["id"]) * 13 + 5)
    z0, z1 = zp + f["cintura"], f["largo"]
    co, tv = M["co"], M["tv"]
    tronco = (M["clase"] == "sup") & (M["brazo"] < 0.3)
    na = 11
    t = np.concatenate([[0, 0.022], np.linspace(0.055, 1, na - 2) ** 1.0])
    zs = z0 + (z1 - z0) * t
    th = 2 * math.pi * np.arange(n) / n
    R0 = _contorno(co, tv[tronco], z0, n, cy) + 0.002
    H = np.array([_contorno(base["co"], base["tv"], max(z, 0.16), n, cy) for z in zs])
    H = _suaviza1(H, 1.6, True, 1)
    R = H + (0.005 + 0.009 * _sube(0.08, 0.45, t))[:, None]
    R[0] = R0
    for i in range(1, na):                                  # la tela cuelga: nunca se mete bajo la cadera
        R[i] = np.maximum(R[i], R[i - 1] + f["vuelo"] * (zs[i - 1] - zs[i]) * (0.25 + 0.75 * float(_sube(0.05, 0.5, t[i]))))
    R[1] = np.maximum(R0 + 0.001, H[1] + 0.004)
    # a resolución alta para que las normales sigan el pliegue aunque la malla sea ligera
    TH = 2 * math.pi * np.arange(N) / N
    fino = lambda A: np.stack([np.interp(TH, np.append(th, 2 * math.pi), np.append(a, a[0])) for a in A])
    RH, HH = _suaviza1(fino(R), 3.0, True, 1), fino(H)
    a1, a2, a3 = azar.rand(3) * 6.28
    tw = TH + 0.16 * np.sin(2 * TH + a1) + 0.09 * np.sin(3 * TH + a2)
    O = np.zeros((na, N))
    for q, k in enumerate(f["ondas"]):
        s_ = k * tw[None, :] + azar.rand() * 6.28 + (azar.rand() - 0.5) * 1.2 * t[:, None]
        cresta = 2 * np.sqrt(np.cos(s_ / 2) ** 2 + 0.09) - 1.38        # cresta redonda, valle estrecho
        fuerza = 0.75 + 0.45 * np.sin((q + 2) * TH + a3 + q)
        O += (1.0, 0.55)[min(q, 1)] * cresta * fuerza[None, :]
    amp = f["pliegue"] * (0.05 + 0.95 * _sube(-0.05, 1.05, t) * (0.35 + 0.65 * t))
    amp[0] = 0.0
    d = amp[:, None] * O
    libre = np.maximum(RH - HH - 0.005, 0.0005)
    RH = RH + np.where(d < 0, -libre * np.tanh(-d / libre), d)
    X = np.stack([RH * np.cos(TH), cy + RH * np.sin(TH), np.repeat(zs[:, None], N, 1) + 0.10 * d * (t[:, None] ** 2)], -1)
    dT = np.roll(X, -1, 1) - np.roll(X, 1, 1)
    dZ = np.gradient(X, axis=0)
    Nn = np.cross(dT, -dZ)
    Nn /= np.maximum(np.linalg.norm(Nn, axis=-1, keepdims=True), 1e-9)
    if (Nn[2, :, :2] * (X[2, :, :2] - [0, cy])).sum() < 0:
        Nn = -Nn
    giro = N // 4                                            # la costura del UV queda atrás (+Y)
    X, Nn, RH = (np.roll(q, -giro, 1)[:, ::F] for q in (X, Nn, RH))
    # canto: pretina doblada hacia adentro arriba y dobladillo con grueso abajo
    eje = np.array([0, cy, 0.0])
    adentro = lambda fila, dr, dz: (fila - eje) * (1 - dr / np.maximum(np.linalg.norm(fila[:, :2] - eje[:2], axis=1), 1e-3))[:, None] * [1, 1, 0] + eje * [1, 1, 0] + fila * [0, 0, 1] + [0, 0, dz]
    X = np.concatenate([[adentro(X[0], 0.007, -0.012)], [adentro(X[0], 0.0015, 0.0012)], X[0:1] - [0, 0, 0.0015], X[1:], [X[-1] - Nn[-1] * 0.0025 - [0, 0, 0.0008]], [X[-1] - Nn[-1] * 0.010 + [0, 0, 0.022]]])
    arr = np.array([0, 0, 1.0])
    Nn = np.concatenate([[-Nn[0]], [Nn[0] * 0.5 + arr * 0.85], Nn, [Nn[-1] * 0.4 - arr * 0.9], [-Nn[-1]]])
    Nn /= np.linalg.norm(Nn, axis=-1, keepdims=True)
    nr = len(X)
    P = np.concatenate([X, X[:, :1]], 1)
    Q = np.concatenate([Nn, Nn[:, :1]], 1)
    arco = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[nr // 2], axis=0), axis=1))])
    vcol = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))])
    uv = np.stack(np.meshgrid(arco / S_uv, (vcol[-3] - vcol) / S_uv), -1).reshape(-1, 2)
    N1 = n + 1
    idx = np.arange(nr * N1).reshape(nr, N1)
    a, b, c, e = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    T = np.concatenate([np.stack([a, e, c], 1), np.stack([a, c, b], 1)])
    V, VN = P.reshape(-1, 3), Q.reshape(-1, 3)
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    if (fn * VN[T].mean(1)).sum() < 0:
        T = T[:, [0, 2, 1]]
    # la blusa se faja: por debajo de la pretina se mete hacia adentro y lo que ya no se ve se quita
    vs = np.unique(tv[tronco])
    zv = co[vs, 2]
    sel = vs[(zv < z0 + 0.030) & (M["W"][vs][:, M["brazos"]].sum(1) < 0.4)]
    ang = (np.arctan2(co[sel, 1] - cy, co[sel, 0]) % (2 * math.pi)) / (2 * math.pi) * n
    j0 = np.floor(ang).astype(int)
    lim = (R0[j0 % n] * (1 - ang + j0) + R0[(j0 + 1) % n] * (ang - j0)) - 0.0065 * _sube(0.030, 0.012, co[sel, 2] - z0) - 0.10 * np.clip(z0 - co[sel, 2], 0, 0.06)
    rr = np.hypot(co[sel, 0], co[sel, 1] - cy)
    k = np.minimum(1, lim / np.maximum(rr, 1e-4))
    co[sel, 0] *= k
    co[sel, 1] = cy + (co[sel, 1] - cy) * k
    quita = tronco & (co[tv][:, :, 2].max(1) < z0 - 0.012)
    for q in ("tv", "tuv", "cn", "mat", "clase", "piel", "brazo"):
        M[q] = M[q][~quita]
    # pesos
    nom = M["nombres"]
    W = np.zeros((len(V), len(nom)))
    j = lambda q: nom.index("Bip01 " + q)
    zc, zr = huesos["muslo"][2], huesos["pierna"][2]
    izq = _sube(-0.17, 0.17, V[:, 0])                       # +X es la izquierda de la persona
    w_m = 0.92 * _sube(0.0, 1.0, (zc + 0.03 - V[:, 2]) / 0.30)     # cuánto manda el muslo
    w_p = 0.84 * _sube(0.0, 1.0, (zr + 0.07 - V[:, 2]) / 0.26)     # y cuánto la pantorrilla
    W[:, j("Pelvis")] += 1 - w_m
    for L, s_ in (("L", izq), ("R", 1 - izq)):
        W[:, j(L + " Thigh")] += w_m * (1 - w_p) * s_
        W[:, j(L + " Calf")] += w_m * w_p * s_
    ts = np.unique(M["tv"][(M["clase"] == "sup") & (M["brazo"] < 0.3)])     # la pretina copia los pesos de la blusa que corona
    for i in np.nonzero(V[:, 2] > z0 - 0.12)[0]:
        v = ts[np.argmin(((co[ts] - V[i]) ** 2).sum(1))]
        m = float(_sube(z0 - 0.12, z0 - 0.02, V[i, 2]))
        W[i] = W[i] * (1 - m) + M["W"][v] * m
    p["_cintura"] = z0
    return dict(co=V, W=W, tv=T, tuv=uv[T], cn=VN[T], mat=np.array(["falda2"] * len(T), dtype=object),
                clase=np.array(["inf"] * len(T), dtype=object), piel=np.zeros(len(T), bool), nombres=nom)


def _mete_debajo(arr, aba, brazos, huesos, holgura=0.013):
    """La pretina de un pantalón ajeno no debe asomar por la camisa: por encima del dobladillo se mete hacia adentro."""
    cy, n = huesos["pelvis"][1], 48
    b = arr["W"][:, brazos].sum(1)[arr["tv"]].mean(1)
    t = arr["tv"][(arr["clase"] == "sup") & (b < 0.3)]
    vs = np.unique(t)
    zb = np.percentile(arr["co"][vs, 2], 2.0)
    co = aba["co"]
    zs = np.arange(zb + 0.012, zb + 0.30, 0.02)
    R = [_contorno(arr["co"], t, z, n, cy) for z in zs]
    zs, R = zs[[k is not None for k in R]], np.array([k for k in R if k is not None])
    # el dobladillo mismo puede abrirse: abajo se usa el primer corte
    # (y un corte puede salir incompleto, por una abertura lateral: ahí mandan los vecinos de altura y de ángulo)
    med = np.median(R[:7], 0)
    med = np.maximum(med, np.median(np.stack([np.roll(med, q) for q in range(-6, 7)]), 0) * 0.90)
    R = np.maximum(R, med * 0.93)
    th = np.arctan2(co[:, 1] - cy, co[:, 0]) % (2 * math.pi) / (2 * math.pi) * n
    j = np.floor(th).astype(int)
    f = th - j
    i = np.clip(np.searchsorted(zs, co[:, 2]) - 1, 0, len(zs) - 1)
    lim = R[i, j % n] * (1 - f) + R[i, (j + 1) % n] * f - holgura
    r = np.hypot(co[:, 0], co[:, 1] - cy)
    lim += np.maximum(zb + 0.01 - co[:, 2], 0) * 0.18           # abajo del dobladillo la cadera sale poco a poco: ni escalón ni bolsa botada
    w = _sube(zb - 0.13, zb + 0.01, co[:, 2])
    k = np.where(r > lim, 1 + w * (lim / np.maximum(r, 1e-4) - 1), 1)
    co[:, 0] *= k
    co[:, 1] = cy + (co[:, 1] - cy) * k
    aba["cn"] = _normales_de(co, aba["tv"])


def _marca_atlas(im, tuv, caras, n):
    m = _mascara(tuv, caras, n)
    return np.asarray(m.filter(_Extremo(9))) > 0


def compone(p):
    """Arma a la persona `p` con sus piezas y la deja en la escena. Devuelve (armadura, malla, datos)."""
    sx = p["sexo"]
    fA = _fuente(p["fuente"], sx)
    fB = _fuente(p.get("arriba"), sx) or fA
    fC = _fuente(p.get("abajo"), sx) or fB
    fD = _fuente(p.get("pies"), sx)
    A = con_gestos(donante(fA, p), p)
    B = donante(fB) if fB != fA else A
    C = donante(fC) if fC != fB else B
    D = donante(fD) if fD else None
    fH = _fuente(p.get("pelo"), sx)
    H = donante(fH) if fH else None
    base = donante(_fuente("S01", sx))
    tronco = (base["mat"] == "body") & (base["W"][:, [i for i, k in enumerate(base["nombres"]) if any(q in k.lower() for q in ("arm", "hand", "finger", "clavicle"))]].sum(1)[base["tv"]].mean(1) < 0.3)
    p["fuente"], p["_arriba"], p["_abajo"], p["_pies"] = fA, fB, fC, fD
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS
    arm, vieja = importa_avatar(p)
    bpy.data.objects.remove(vieja)
    h = lambda n: np.array(arm.data.bones["Bip01 " + n].head_local)
    huesos = dict(pelvis=h("Pelvis"), muslo=h("L Thigh"), pierna=h("L Calf"), pie=h("L Foot"), brazo=h("L UpperArm"), antebrazo=h("L Forearm"), mano=h("L Hand"))
    zi = np.array([ZONAS.index(_zona(n)) for n in B["nombres"]])
    # ── qué caras se toman de quién ──
    cuerpo = lambda M: M["mat"] == "body"
    bajo = lambda M: M["baja"] > 0.5
    E = base if p.get("abierta") and p["sexo"] == "m" else B     # con la camisa abierta, el cuello y el escote son los del cuerpo base
    qa, qc = _pega_cabeza(A, E, p.get("solape", 0.12 if p.get("quita_uv") else 0.03))      # solape: cuánto sube el cuello de B por debajo de la cara de A
    if p.get("sin_collar"):
        cz = qa["co"][qa["tv"]].mean(1)[:, 2]
        prin = A["principal"][np.nonzero(((A["mat"] == "head") & (~A["principal"] | (1 - A["tuv"][:, :, 1].mean(1) < CORTE_CUELLO))) | (A["mat"] == "opacity"))[0]]
        qa = _toma(dict(qa, nombres=A["nombres"]), (qa["mat"] != "head") | prin | (cz > h("Neck")[2] + 0.02) | (qa["co"][qa["tv"]].mean(1)[:, 1] > h("Neck")[1]))
    if fH:                                                    # melena de otro avatar: mismas proporciones de cráneo
        pel = _toma(H, H["mat"] == "opacity")
        ojos_de = lambda Q: Q["co"][Q["W"][:, [Q["nombres"].index("Bip01 LEye"), Q["nombres"].index("Bip01 REye")]].max(1) > 0.5].mean(0)
        pel["co"] += ojos_de(A) - ojos_de(H)
        qa = _junta([_toma(dict(qa, nombres=A["nombres"]), qa["mat"] != "opacity"), pel])
    if sx == "m":                                             # mechones sueltos por delante de la oreja: la patilla termina a media oreja
        oj_ = A["co"][A["W"][:, [A["nombres"].index("Bip01 LEye"), A["nombres"].index("Bip01 REye")]].max(1) > 0.5].mean(0)
        c_ = qa["co"][qa["tv"]].mean(1) - oj_
        sobra_ = (qa["mat"] == "opacity") & (((c_[:, 2] < -0.012) & (c_[:, 1] < 0.080)) | ((c_[:, 2] < -0.022) & (c_[:, 1] < 0.102))) & (np.abs(c_[:, 0]) > 0.045)
        if sobra_.any():
            qa = _toma(dict(qa, nombres=A["nombres"]), ~sobra_)
    del_B = cuerpo(B) & ((B["clase"] == "sup") | ((B["clase"] == "cuerpo") & ~bajo(B)))
    # camiseta interior o pechera sin teñir (torso, no piel): también es la prenda
    ctr = B["co"][B["tv"]].mean(1)
    del_B = del_B.copy()
    zt_ = B["W"][:, zi == 2].sum(1)[B["tv"]].mean(1) + B["W"][:, zi == 3].sum(1)[B["tv"]].mean(1)
    dentro = cuerpo(B) & (B["clase"] == "cuerpo") & ~B["piel"] & ~bajo(B) & (zt_ > 0.6) & (ctr[:, 2] < h("Neck")[2] - 0.08)
    pb = _toma(B, del_B)
    pb["clase"][dentro[np.nonzero(del_B)[0]]] = "sup"
    desnudo = fB.endswith("Sports_Male_01")                   # el cuerpo base de ellos: torso de piel (va con short y short de baño)
    if desnudo:
        pb["clase"][:], pb["piel"][:] = "cuerpo", True
    if E is not B or desnudo:                                 # escote y torso de cuerpos distintos: las orillas no casan punto a punto
        print("   unión del pecho: %d caras de traslape" % prendas.solapa(qc, pb))
    # ── ropa al cuerpo ──
    i_br = np.nonzero((zi == 0) | (zi == 1))[0]
    ajuste = None
    if p.get("entalle", 1.0) and not desnudo:
        en_b = np.zeros(len(base["co"]), bool)
        en_b[np.unique(base["tv"][base["mat"] == "body"])] = True
        ajuste = entalla(pb, dict(co=base["co"], tv=base["tv"][tronco], W=base["W"], cuerpo=en_b), huesos, i_br, sx, p.get("holgado", 1.0))
        if E is B:
            ajuste(qc["co"], qc["W"])
        else:
            qc["W"], qc["nombres"] = qc["W"][:, [E["nombres"].index(k) for k in B["nombres"]]], B["nombres"]
    if p.get("manga", True) and not desnudo and (pb["clase"] == "sup").any():
        hom_ = [i for i, k in enumerate(B["nombres"]) if any(q in k for q in ("UpperArm", "Forearm"))]
        ts_ = np.zeros(len(pb["co"]), bool)
        ts_[np.unique(pb["tv"][pb["clase"] == "sup"])] = True
        bz_ = [i for i, k in enumerate(base["nombres"]) if any(q in k for q in ("UpperArm", "Forearm", "Clavicle"))]
        peso_ = _sube(0.15, 0.70, pb["W"][:, hom_].sum(1)) * ts_
        if peso_.max() > 0.5:
            print("   mangas ceñidas: hasta %.0f mm" % prendas.cine_manga(pb, peso_, base, (base["mat"] == "body") & (base["W"][:, bz_].sum(1)[base["tv"]].mean(1) > 0.3), afloja=float(p.get("manga", 0.35))))
            en_ = pb["clase"] == "sup"
            sua_ = _normales_de(pb["co"], pb["tv"])
            k_ = peso_[pb["tv"]][..., None] * en_[:, None, None] * 0.6
            pb["cn"] = pb["cn"] * (1 - k_) + sua_ * k_
            pb["cn"] /= np.maximum(np.linalg.norm(pb["cn"], axis=2, keepdims=True), 1e-9)
    # ── top corto o camisa abierta: abajo va la piel del cuerpo base ──
    panza, zp_ = None, h("Pelvis")[2]
    if p.get("corta"):
        zc_ = zp_ + p["corta"]
        tela_ = (pb["clase"] == "sup") & (pb["W"][:, i_br].sum(1)[pb["tv"]].mean(1) < 0.35)
        pb = prendas.corta(pb, tela_, zc_, doblez=0.014)
        panza = prendas.piel_bajo(base, i_br, None, zp_ + (p["falda"].get("cintura", 0.165) - 0.05 if p.get("falda") else 0.005), zc_ + 0.022, 0.010, 0.014)
    elif p.get("abierta"):                                    # la playera de adentro (zona blanca de arriba del atlas) se quita
        v_, u_ = 1 - pb["tuv"][:, :, 1].mean(1), pb["tuv"][:, :, 0].mean(1)
        dentro_ = (v_ < 0.115) & (u_ > 0.29) & (u_ < 0.69)
        zs_ = pb["co"][pb["tv"][dentro_]][:, :, 2]
        pb = prendas.sub(pb, ~dentro_)
        print("   ruedo parejo por la espalda: %d puntos" % prendas.empareja_ruedo(pb, (pb["clase"] == "sup") & (pb["W"][:, i_br].sum(1)[pb["tv"]].mean(1) < 0.5)))
        pb["cn"] = _normales_de(pb["co"], pb["tv"])
        cb_ = pb["co"][pb["tv"]].mean(1)
        fo_ = prendas.forro(pb, (pb["clase"] == "sup") & (pb["W"][:, i_br].sum(1)[pb["tv"]].mean(1) < 0.5) & (cb_[:, 1] < 0.06))
        panza = prendas.piel_bajo(base, i_br, None, zp_ + 0.005, h("Neck")[2] + 0.02, 0.008, 0.006, frente=0.118)
        for q_ in (panza,):
            q_["W"], q_["nombres"] = q_["W"][:, [base["nombres"].index(k) for k in B["nombres"]]], B["nombres"]
        print("   piel bajo la camisa: %d puntos metidos" % prendas.bajo_tela([qc, panza], pb, (pb["clase"] == "sup") & (cb_[:, 2] < h("Neck")[2] - 0.02), 0.006))
        pb = _junta([pb, fo_])
        print("   camisa abierta: fuera %d caras de la playera (%.2f–%.2f m)" % (dentro_.sum(), zs_.min(), zs_.max()))
    if panza is not None and panza["nombres"] is not B["nombres"]:
        panza["W"] = panza["W"][:, [base["nombres"].index(k) for k in B["nombres"]]]
        panza["nombres"] = B["nombres"]
    partes = [qa, qc, pb]
    q_inf = _toma(C, cuerpo(C) & (C["clase"] == "inf")) if not p.get("falda") else None
    if D is None:
        q_pie = _toma(C, cuerpo(C) & (C["clase"] == "cuerpo") & bajo(C))
        dueno = C
    else:
        z = D["co"][D["tv"]].mean(1)[:, 2]
        tope = max(p["falda"]["largo"] + 0.10, 0.44) if p.get("falda") else p["short"] + 0.10 if p.get("short") else 0.62
        q_pie = _toma(D, cuerpo(D) & (D["clase"] == "cuerpo") & bajo(D) & (z < tope))
        dueno = D
        if p.get("falda") and len(q_pie["co"]):              # por dentro de la falda la pierna se afina: al caminar no la atraviesa
            c_, z0_ = q_pie["co"], p["falda"]["largo"]
            for lado_ in (c_[:, 0] > 0, c_[:, 0] <= 0):
                eje_ = c_[lado_ & (np.abs(c_[:, 2] - z0_) < 0.09)][:, :2].mean(0)
                k_ = 1 - 0.40 * _sube(z0_ + 0.01, z0_ + 0.12, c_[lado_, 2])
                c_[lado_, :2] = eje_ + (c_[lado_, :2] - eje_) * k_[:, None]
    # ── formas ──
    if q_inf is not None and p.get("plancha", True):
        if ajuste:                                           # cadera y tiro siguen a la camisa ya entallada
            ajuste(q_inf["co"], q_inf["W"])
        zap_ = np.unique(q_pie["tv"][~q_pie["piel"]]) if len(q_pie["tv"]) else []
        plancha(q_inf, np.ones(len(q_inf["tv"]), bool), huesos, zapato=dict(co=q_pie["co"], vs=zap_) if len(zap_) else None, **dict(dict(ancho=0.86, tobillo=0.80) if sx == "m" else dict(ancho=0.92, tobillo=0.84), **(p.get("plancha") or {})))
    if q_inf is not None:
        print("   hoyos tapados en el pantalón: %d" % prendas.tapa_hoyos(q_inf, np.ones(len(q_inf["tv"]), bool)))
    if q_inf is not None and p.get("sube"):                   # cintura más alta
        q_inf["co"][:, 2] += p["sube"] * _sube(zp_ - 0.09, zp_ + 0.02, q_inf["co"][:, 2])
    if q_inf is not None and p.get("short"):                  # pantalón → short: corte recto a esa altura sobre el piso
        q_inf = prendas.corta(q_inf, np.ones(len(q_inf["tv"]), bool), p["short"], doblez=0.018, grueso=0.004)
    if q_inf is not None and np.percentile(q_inf["co"][:, 2], 2) > 0.25 and len(q_pie["co"]):
        # bermuda: la rodilla que tapa la tela se centra en la pierna del pantalón y se afina; al doblarse no la atraviesa
        c_, t_ = q_pie["co"], q_inf["co"]
        z0_ = np.percentile(t_[:, 2], 2)
        for s_ in (1, -1):
            v_ = np.nonzero(c_[:, 0] * s_ > 0)[0]
            tela_ = t_[(t_[:, 0] * s_ > 0) & (t_[:, 2] < z0_ + 0.08)]
            cen_, med_ = (tela_[:, :2].min(0) + tela_[:, :2].max(0)) / 2, (tela_[:, :2].max(0) - tela_[:, :2].min(0)) / 2
            an_ = c_[v_][np.abs(c_[v_, 2] - z0_) < 0.05][:, :2]
            eje_, ra_ = (an_.min(0) + an_.max(0)) / 2, (an_.max(0) - an_.min(0)) / 2
            w_ = _sube(z0_ - 0.09, z0_ - 0.005, c_[v_, 2])[:, None]
            e_ = 1 - w_ * (1 - np.minimum(0.70 * med_ / ra_, 1.0))
            e_ *= 1 - 0.30 * _sube(z0_ + 0.015, z0_ + 0.07, c_[v_, 2])[:, None]
            c_[v_, :2] = eje_ + (cen_ - eje_) * w_ + (c_[v_, :2] - eje_) * e_
        p["_ruedo"] = z0_
        print("   forro metido: %d puntos" % prendas.forro_dentro(q_inf))
        mu_ = [i for i, k in enumerate(B["nombres"]) if k.endswith("Thigh")]
        print("   muslo por dentro del short: %d caras" % prendas.muslo_dentro(q_pie, [h(B["nombres"][i].replace("Bip01 ", "")) - np.array([0, 0, 0.05]) for i in mu_], mu_))
    dens = [np.linalg.norm(np.cross(pb["co"][pb["tv"][:, 1]] - pb["co"][pb["tv"][:, 0]], pb["co"][pb["tv"][:, 2]] - pb["co"][pb["tv"][:, 0]]), axis=1).sum(),
            np.abs(np.linalg.det(np.stack([pb["tuv"][:, 1] - pb["tuv"][:, 0], pb["tuv"][:, 2] - pb["tuv"][:, 0]], 1))).sum()]
    if p.get("falda"):
        pb["brazos"] = np.nonzero((zi == 0) | (zi == 1))[0]
        brazo = pb["W"][:, pb["brazos"]].sum(1)
        pb["brazo"] = brazo[pb["tv"]].mean(1)
        if panza is not None:                                 # con top corto, la falda ciñe a la piel, no a la blusa
            tm_ = dict(panza, clase=np.array(["sup"] * len(panza["tv"]), dtype=object), brazos=pb["brazos"], brazo=np.zeros(len(panza["tv"])))
            q_f = falda(tm_, p, huesos, dict(co=base["co"], tv=base["tv"][tronco]), math.sqrt(dens[0] / dens[1]))
            panza = prendas.compacta(dict(tm_, clase=np.array(["cuerpo"] * len(tm_["tv"]), dtype=object)))
        else:
            q_f = falda(pb, p, huesos, dict(co=base["co"], tv=base["tv"][tronco]), math.sqrt(dens[0] / dens[1]))
        partes[2] = pb
        partes.append(q_f)
    if q_inf is not None:
        if panza is not None or desnudo:
            bt_ = base["tv"][tronco]
            prendas.despeja(q_inf, lambda z: _contorno(base["co"], bt_, z, 48, huesos["pelvis"][1]), np.arange(zp_ - 0.06, zp_ + 0.12, 0.012), huesos["pelvis"][1], 0.005)
            q_inf["cn"] = _normales_de(q_inf["co"], q_inf["tv"])
            prendas.bajo_tela([pb] if desnudo else [panza], q_inf, q_inf["co"][q_inf["tv"]].mean(1)[:, 2] > zp_ - 0.24, 0.010, 0.05, 0.036, 0.02)
            if p.get("abierta"):                              # la camisa va por fuera del pantalón
                it_ = q_inf["tv"]
                alto_ = np.percentile(q_inf["co"][:, 2], 99.5)
                prendas.despeja(pb, lambda z: _contorno(q_inf["co"], it_, z, 48, huesos["pelvis"][1]), np.arange(min(alto_ - 0.16, np.percentile(pb["co"][np.unique(pb["tv"][pb["clase"] == "sup"]), 2], 1) - 0.02), alto_ - 0.004, 0.012), huesos["pelvis"][1], 0.007)
                su_ = (pb["clase"] == "sup") & (pb["co"][pb["tv"]].mean(1)[:, 2] < alto_ + 0.03)
                print("   pantalón bajo la camisa: %d puntos metidos" % prendas.bajo_tela([q_inf], pb, su_, 0.008, 0.06, 0.045, 0.02))
                prendas.bajo_tela([panza], q_inf, q_inf["co"][q_inf["tv"]].mean(1)[:, 2] > zp_ - 0.24, 0.010, 0.06, 0.05, 0.02)
            zt_ = np.percentile(q_inf["co"][:, 2], 99.5)
            prendas.acompana(q_inf, pb if desnudo else panza, zt_ - 0.13, zt_ - 0.045)
        elif C is not B or p.get("mete"):
            _mete_debajo(pb, q_inf, (zi == 0) | (zi == 1), huesos)
        partes.append(q_inf)
    partes.append(q_pie)
    # ── atlas del cuerpo ──
    extras = []                                               # lo que choca en el atlas (piel del cuerpo base, short) busca su lugar libre
    if q_inf is not None and (p.get("short") or desnudo or p.get("reacomoda")):
        extras.append((q_inf, C, False))
    if panza is not None:
        extras.append((panza, base, True))
    if extras:
        oc_ = np.zeros((1024, 1024), bool)
        for q in [pb, q_pie] + ([q_inf] if q_inf is not None and not any(e[0] is q_inf for e in extras) else []):
            oc_ |= _marca_atlas(None, q["tuv"], np.nonzero(q["mat"] == "body")[0], 1024)
        for q, _, es_piel in extras:
            q["_viejo"] = q["tuv"]
            q["tuv"], notas_ = prendas.acomoda(q["tuv"], oc_, (q["co"][q["tv"]].mean(1)[:, 2] > zp_ + 0.375).astype(int) if es_piel and p.get("abierta") else None)
            oc_ |= _marca_atlas(None, q["tuv"], range(len(q["tuv"])), 1024)
            print("   reacomodo en el atlas (%s):" % ("piel" if es_piel else "prenda"), " · ".join(notas_))
        if panza is not None:
            partes.append(panza)
    p["_tx"] = _atlas(p, A, B, C, D, pb, q_inf if not any(e[0] is q_inf for e in extras) else None, q_pie, dueno, extras, E)
    R = _junta(partes)
    if p.get("bella") is not False:                           # cara pareja y malla afinada, antes de esculpir (herramientas/estudio/escultura.py)
        antes_ = len(R["tv"])
        print("   simetría:", escultura.simetriza(R, p.get("simetria", 0.86)))
        R = escultura.afina(R, escultura.topes(R))
        print("   malla afinada: %d → %d triángulos" % (antes_, len(R["tv"])))
    # ── de vuelta a Blender ──
    me = bpy.data.meshes.new("cuerpo")
    me.from_pydata(R["co"].tolist(), [], R["tv"].tolist())
    capa = me.uv_layers.new(name="UVMap")
    capa.data.foreach_set("uv", R["tuv"].astype(np.float32).ravel())
    noms = [k for k in ("body", "head", "opacity", "falda2") if (R["mat"] == k).any()]
    for k in noms:
        me.materials.append(bpy.data.materials.new("x_" + k))
    me.polygons.foreach_set("material_index", np.array([noms.index(k) for k in R["mat"]], np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(R["tv"]), bool))
    CL = ["otro", "cuerpo", "sup", "inf"]
    at = me.attributes.new("clase", "INT", "FACE")
    at.data.foreach_set("value", np.array([CL.index(c) for c in R["clase"]], np.int32))
    for j in range(len(N_GESTOS)):
        at = me.attributes.new("_G%d" % j, "FLOAT_VECTOR", "POINT")
        at.data.foreach_set("vector", R["G"][:, j].astype(np.float32).ravel())
    at = me.attributes.new("piel", "INT", "FACE")
    at.data.foreach_set("value", R["piel"].astype(np.int32))
    me.update()
    me.normals_split_custom_set(R["cn"].reshape(-1, 3).tolist())
    me.update()
    malla = bpy.data.objects.new("cuerpo", me)
    bpy.context.scene.collection.objects.link(malla)
    _aplica_pesos(malla, R["W"] / np.maximum(R["W"].sum(1, keepdims=True), 1e-9), R["nombres"])
    malla.parent = arm
    mod = malla.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    bpy.context.view_layer.update()
    return arm, malla


def datos_de(malla):
    """Lee de la malla de Blender lo que necesitan texturas, zonas y materiales."""
    me = malla.data
    nP = len(me.polygons)
    lv = np.zeros(nP * 3, np.int64)
    me.loops.foreach_get("vertex_index", lv)
    uv = np.zeros(nP * 6)
    me.uv_layers.active.data.foreach_get("uv", uv)
    mi = np.zeros(nP, np.int64)
    me.polygons.foreach_get("material_index", mi)
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    c, q = np.zeros(nP, np.int32), np.zeros(nP, np.int32)
    me.attributes["clase"].data.foreach_get("value", c)
    me.attributes["piel"].data.foreach_get("value", q)
    tv = lv.reshape(nP, 3)
    clase = np.array(["otro", "cuerpo", "sup", "inf"], dtype=object)[c]
    mats = [m.name.split(".")[0].split("_")[-1] if m else "" for m in me.materials]
    return clase, dict(tuv=uv.reshape(nP, 3, 2), mi=mi, mats=mats, piel=q > 0, tv=tv, zc=co[tv].mean(1)[:, 2], clase=clase, co=co)


def _lee(fuente, clave, tipo, n=2048):
    r = textura_de(dict(fuente=fuente), clave, tipo)
    if not r:
        base = {"normal": (0.5, 0.5, 1.0), "specular": (0.03,) * 3, "color": (0.5,) * 3}[tipo]
        return np.zeros((n, n, 3), np.float32) + np.array(base, np.float32)
    im = Image.open(r).convert("RGB")
    if im.size != (n, n):
        im = im.resize((n, n), Image.LANCZOS)
    return np.asarray(im).astype(np.float32) / 255.0


def _pareja(L, en, ref, cuanto=0.7, radio=26.0):
    """Manchas anchas de la piel parejas (Lab): la unión entre islas del desplegado no se nota; el poro y la vena se quedan."""
    e = en.astype(np.float32)
    pes = np.maximum(_desenfoca(e, radio), 1e-3)
    ancho = np.stack([_desenfoca((L[..., k] - ref[k]).astype(np.float32) * e, radio) / pes for k in range(3)], -1)
    return L - cuanto * ancho * e[..., None]


def _atlas(p, A, B, C, D, pb, q_inf, q_pie, dueno, extras=(), E=None):
    """Un solo juego de texturas de cuerpo con las piezas de cada donante en su lugar (el desplegado es el
    mismo en todo Rocketbox) y la piel de todos llevada al tono del cuello de la cabeza `fuente`."""
    n = 2048
    col, nor, esp = (_lee(B["fuente"], "body", k, n) for k in ("color", "normal", "specular"))
    cab = _lee(A["fuente"], "head", "color", n)
    zona = cab[int(.55 * n):int(.66 * n), int(.38 * n):int(.62 * n)].reshape(-1, 3)
    zona = zona[zona.max(1) > 0.1]
    meta = np.median(_lab(zona), 0)
    if E is not A:                                           # escote y cuello de B sobre la textura de la cabeza de A
        cabB, norB, espB = (_lee(E["fuente"], "head", k, n) for k in ("color", "normal", "specular"))
        yy = np.mgrid[0:n, 0:n][0] / float(n)
        v = 1 - E["tuv"][:, :, 1].mean(1)
        mB = np.asarray(_mascara(E["tuv"], np.nonzero((E["principal"] & (v >= CORTE_CUELLO - 0.10)) | E["cuello_extra"])[0], n).filter(_Extremo(9))).astype(np.float32) / 255
        ref = cabB[int(.55 * n):int(.66 * n), int(.38 * n):int(.62 * n)].reshape(-1, 3)
        dt = meta - np.median(_lab(ref[ref.max(1) > .1]), 0)
        w = (mB * _sube(CORTE_CUELLO - 0.045, CORTE_CUELLO - 0.005, yy))[..., None].astype(np.float32)
        isla_ = np.asarray(_mascara(E["tuv"], np.nonzero(E["principal"] | E["cuello_extra"])[0], n).filter(_Extremo(5, np.minimum))).astype(np.float32) / 255
        rel = _desenfoca_rgb(cabB * isla_[..., None], n / 60.0) / np.maximum(_desenfoca(isla_, n / 60.0), 0.02)[..., None]
        cabB = cabB * isla_[..., None] + np.clip(rel, 0, 1) * (1 - isla_[..., None])       # el fondo del atlas no se mete por la orilla
        y0 = int((CORTE_CUELLO - 0.10) * n)                      # fuera los mechones sueltos pintados en el cuello de B
        cu = Image.fromarray(_a8(cabB[y0:int(0.86 * n)])).resize((n // 2, (int(0.86 * n) - y0) // 2), Image.LANCZOS)
        liso = np.asarray(cu.filter(ImageFilter.MedianFilter(25)).filter(ImageFilter.GaussianBlur(2)).resize((n, int(0.86 * n) - y0), Image.BICUBIC)).astype(np.float32) / 255
        dif = np.abs((cabB[y0:int(0.86 * n)] - liso).mean(2))
        kk = np.clip(_desenfoca(_sube(0.010, 0.035, dif).astype(np.float32), 2.0) * 2, 0, 1)[..., None]
        cabB[y0:int(0.86 * n)] = cabB[y0:int(0.86 * n)] * (1 - kk) + liso * kk
        cambiada = np.clip(_lab_a_rgb(_lab(cabB) + dt), 0, 1).astype(np.float32)
        cab = cab * (1 - w) + cambiada * w
        y1 = int(0.86 * n)
        espB[y0:y1] = _desenfoca_rgb(espB[y0:y1], 24.0)
        norB[y0:y1] = _desenfoca_rgb(norB[y0:y1], 14.0)          # y el relieve de collares y cadenas
        norA, espA = (_lee(A["fuente"], "head", k, n) for k in ("normal", "specular"))
        cabeza = dict(color=cab, normal=norA * (1 - w) + norB * w, specular=espA * (1 - w) + espB * w)
    else:
        cabeza = None

    def tono(img, M, sel):
        """Lleva la piel de las caras `sel` de un donante al tono de la cabeza."""
        if not sel.any():
            return img
        m = np.asarray(_mascara(M["tuv"], np.nonzero(sel)[0], n).filter(_Extremo(9))).astype(np.float32) / 255
        L = _lab(img)
        s = m > 0.5
        d = meta - np.median(L[s][::7], 0)
        return img * (1 - m[..., None]) + np.clip(_lab_a_rgb(L + d), 0, 1).astype(np.float32) * m[..., None]
    col = tono(col, pb, pb["piel"])
    # piel del torso y los hombros: fuera collares, tirantes interiores y el ribete de encaje que quedó de su lado del corte
    zi_ = np.array([ZONAS.index(_zona(k)) for k in B["nombres"]])
    tor = pb["piel"] & (pb["mat"] == "body") & (pb["W"][:, zi_ == 1].sum(1)[pb["tv"]].mean(1) < 0.75) & (pb["co"][pb["tv"]].mean(1)[:, 2] > 1.0)
    if p["sexo"] == "f" and tor.any():
        mt = np.asarray(_mascara(pb["tuv"], np.nonzero(tor)[0], n)).astype(np.float32) / 255
        Lp = _lab(col)
        ref_ = np.median(Lp[mt > 0.5][::7], 0)
        limpio = mt * _sube(16, 9, np.hypot(Lp[..., 1] - ref_[1], Lp[..., 2] - ref_[2])) * _sube(24, 13, np.abs(Lp[..., 0] - ref_[0]))
        limpio = (_desenfoca(limpio.astype(np.float32), 1.5) > 0.93).astype(np.float32)
        an, ga = np.zeros_like(col), np.zeros((n, n), np.float32)
        for rad in (n / 200.0, n / 60.0, n / 20.0):          # relleno con la piel limpia más cercana
            gk = _desenfoca(limpio, rad)
            ck = _desenfoca_rgb(col * limpio[..., None], rad) / np.maximum(gk, 0.02)[..., None]
            q = np.clip(gk * 8, 0, 1) * (1 - ga)
            an += ck * q[..., None]
            ga += q
        an = np.where(ga[..., None] > 0.02, an / np.maximum(ga, 0.02)[..., None], np.clip(_lab_a_rgb(ref_[None])[0], 0, 1))
        dentro_ = np.asarray(_mascara(pb["tuv"], np.nonzero(tor)[0], n).filter(_Extremo(3))).astype(np.float32) / 255
        w = (np.clip(1 - limpio, 0, 1) * dentro_)[..., None]
        col = (col * (1 - w) + np.clip(an, 0, 1) * w).astype(np.float32)
        w = (dentro_ * 0.8)[..., None]
        nor = nor * (1 - w) + _desenfoca_rgb(nor, 12.0) * w
        esp = esp * (1 - w) + np.median(esp[mt > 0.5][::7], 0) * w      # el brillo pintado del collar tampoco
    # y del lado de la tela, la orilla con restos de piel pintada toma el color de la tela
    ts_ = (pb["clase"] == "sup") & (pb["mat"] == "body")
    if p["sexo"] == "f" and ts_.any() and tor.any():
        mt = np.asarray(_mascara(pb["tuv"], np.nonzero(ts_)[0], n)).astype(np.float32) / 255
        Lp = _lab(col)
        rt, rp = np.median(Lp[mt > 0.5][::7], 0), np.median(Lp[np.asarray(_mascara(pb["tuv"], np.nonzero(tor)[0], n)) > 0][::7], 0)
        if np.linalg.norm(rt - rp) > 20:
            orilla = _sube(0.985, 0.90, _desenfoca(mt, 9.0)) * mt
            u_ = ((Lp - rt) @ (rp - rt)) / ((rp - rt) @ (rp - rt))       # 0 = tela, 1 = piel
            sucio = np.clip(_desenfoca((orilla * _sube(0.25, 0.5, u_)).astype(np.float32), 1.5) * 2.5, 0, 1)
            sano = mt * (1 - sucio) * _sube(0.45, 0.25, u_)
            rell = _desenfoca_rgb(col * sano[..., None], 12.0) / np.maximum(_desenfoca(sano.astype(np.float32), 12.0), 0.02)[..., None]
            rell = np.where((_desenfoca(sano.astype(np.float32), 12.0) > 0.03)[..., None], rell, np.clip(_lab_a_rgb(rt[None])[0], 0, 1))
            gm = np.asarray(_mascara(pb["tuv"], np.nonzero(ts_)[0], n).filter(_Extremo(3))).astype(np.float32) / 255
            w = (np.maximum(sucio * mt, 0) * gm)[..., None]
            col = (col * (1 - w) + np.clip(rell, 0, 1) * w).astype(np.float32)
    if p.get("sin_tatuaje"):                                 # dibujos en el brazo: se rellenan con el tono de alrededor
        zi_ = np.array([ZONAS.index(_zona(k)) for k in B["nombres"]])
        br = pb["piel"] & (pb["W"][:, zi_ == 1].sum(1)[pb["tv"]].mean(1) > 0.6)
        mt = np.asarray(_mascara(pb["tuv"], np.nonzero(br)[0], n)).astype(np.float32) / 255
        ancho = _desenfoca_rgb(col * mt[..., None], n / 22.0) / np.maximum(_desenfoca(mt, n / 22.0), 0.02)[..., None]
        dif = _sube(0.014, 0.045, np.abs(_desenfoca_rgb(col, 2.0) - ancho).max(2)).astype(np.float32) * mt
        w = np.clip(_desenfoca(dif, 6.0) * 2.2, 0, 1)[..., None] * mt[..., None]
        col = col * (1 - w) + ancho * w
        w = _desenfoca(mt, 6.0)[..., None]                   # y su relieve
        nor = nor * (1 - w) + _desenfoca_rgb(nor, 30.0) * w
    if B["fuente"].endswith("Sports_Male_01"):               # torso de piel completo: brazos, pecho y espalda del mismo tono
        en_ = np.asarray(_mascara(pb["tuv"], range(len(pb["tuv"])), n)) > 0
        L_ = _lab(col)
        pi_ = pb["piel"] & (pb["mat"] == "body")
        L_ = prendas.cose_tono(_pareja(L_, en_, np.median(L_[en_][::7], 0)), pb["tuv"][pi_], pb["co"], pb["tv"][pi_])
        en_ = en_ | (_desenfoca(en_.astype(np.float32), 2.0) > 0.05)
        col = np.where(en_[..., None], np.clip(_lab_a_rgb(L_), 0, 1), col).astype(np.float32)
    ocup = _marca_atlas(None, pb["tuv"], range(len(pb["tuv"])), n)
    for q, M in ((q_inf, C), (q_pie, dueno)):
        if q is None or not len(q["tv"]):
            continue
        m = _marca_atlas(None, q["tuv"], range(len(q["tuv"])), n)
        if M is not B:
            choque = float((m & ocup).sum()) / max(float(m.sum()), 1)
            if choque > 0.02:
                print("! %s: %.0f %% del atlas de %s choca con la prenda de arriba" % (p["id"], 100 * choque, M["fuente"].split("/")[-1]))
            c2 = tono(_lee(M["fuente"], "body", "color", n), q, q["piel"])
            m = m & ~ocup
            col[m] = c2[m]
            nor[m] = _lee(M["fuente"], "body", "normal", n)[m]
            esp[m] = _lee(M["fuente"], "body", "specular", n)[m]
        else:
            t2 = tono(col, q, q["piel"])
            col = t2
        ocup = ocup | m
    for q, M, es_piel in extras:                             # piezas reacomodadas; la piel, al tono de la cara y sin el traje de baño del cuerpo base
        ps_ = [_lee(M["fuente"], "body", k, n) for k in ("color", "normal", "specular")]
        if es_piel:
            L_ = _lab(ps_[0])
            ref_ = np.median(L_[np.asarray(_mascara(q["_viejo"], range(len(q["tuv"])), n)) > 0][::7], 0)
            raro = np.clip(_desenfoca((_sube(12, 20, np.hypot(L_[..., 1] - ref_[1], L_[..., 2] - ref_[2])) * 1.0).astype(np.float32), 4.0) * 2, 0, 1)[..., None]
            ps_[0] = ps_[0] * (1 - raro) + np.clip(_lab_a_rgb(ref_[None])[0], 0, 1) * raro
            en_ = np.asarray(_mascara(q["_viejo"], range(len(q["tuv"])), n)) > 0
            ps_[0] = np.clip(_lab_a_rgb(_pareja(_lab(ps_[0].astype(np.float32)), en_, ref_) + (meta - ref_)), 0, 1).astype(np.float32)
        for a_, b_ in zip((col, nor, esp), ps_):
            prendas.pinta(a_, b_, q["_viejo"], q["tuv"], ocup)
        ocup = ocup | _marca_atlas(None, q["tuv"], range(len(q["tuv"])), n)
    os.makedirs(TMP, exist_ok=True)
    sal = {}

    def guarda(clave, tipo, a):
        r = os.path.join(TMP, "%s_%s_%s_atlas.png" % (p["id"], clave, tipo))
        Image.fromarray(_a8(a)).save(r, compress_level=1)
        sal[(clave, tipo)] = r
    if p.get("pelo"):
        sal[("opacity", "color")] = textura_de(dict(fuente=_fuente(p["pelo"], p["sexo"])), "opacity")
    guarda("body", "color", col), guarda("body", "normal", nor), guarda("body", "specular", esp)
    if cabeza:
        for t, a in cabeza.items():
            guarda("head", t, a)
    return sal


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


def _limpio(nombre):
    """Nombre público de un material: «vestido__tela.001» → «vestido»."""
    return nombre.split(".")[0].split("__")[0]


COLORES_DEPURA = {"camisa": "#ff2020", "pantalon": "#2040ff", "falda": "#20c0ff", "vestido": "#ff20ff"}


def cierra_cabeza(p, malla, fin):
    """Ya con todo lo demás hecho: la cara y el ojo toman más lugar en la textura y se guardan los tres mapas de la cabeza."""
    if "_cabeza" not in p:
        return
    ojo_uv, c, nrm, mr = p["_cabeza"]
    me = malla.data
    mats = [_limpio(m.name) if m else "" for m in me.materials]
    mi = np.zeros(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", mi)
    f = np.nonzero(np.array([mats[i] == "cabeza" for i in mi]))[0]
    capa = me.uv_layers.active
    uv = np.zeros(len(me.loops) * 2, np.float32)
    capa.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 3, 2)
    nue, (c, nrm, mr) = rostro.reacomoda(uv[f].astype(float) % 1.0000001, ojo_uv, (c, nrm, mr), (TEX, TEX_N, TEX_N))
    uv[f] = nue
    capa.data.foreach_set("uv", uv.ravel())
    fin["cabeza"] = _guarda_webp(Image.fromarray(_a8(c)), os.path.join(TMP, p["id"] + "_cabeza.webp"), 84)
    fin["cabeza_n"] = _guarda_jpg444(Image.fromarray(_a8(nrm)), os.path.join(TMP, p["id"] + "_cabeza_n.jpg"))
    fin["cabeza_mr"] = _guarda_jpg444(Image.fromarray(_a8(mr)), os.path.join(TMP, p["id"] + "_cabeza_mr.jpg"), 84)


def viste(p, malla, clase, datos, rutas, depura=False):
    """Crea los materiales finales y reparte las caras. Devuelve la lista de nombres."""
    me = malla.data
    mats_fbx = datos["mats"]
    mi = datos["mi"]
    orden = ["cuerpo", "cabeza", "pelo"]
    for k in (p["sup"], p["inf"], p["inf"] + "__tela") + PIEZAS:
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
                c = COLORES_DEPURA[_limpio(nombre)] if depura else p["colores"][_limpio(nombre)]
                creado[nombre] = _material(nombre, rutas["body"], color=hexa_lineal(c), rugosidad=0.8)
        return creado[nombre]
    destino = []
    for f in range(len(me.polygons)):
        c = clase[f]
        if mats_fbx[mi[f]] == "falda2":
            destino.append(p["inf"] + "__tela")          # misma prenda tintable, sin textura propia
        elif c == "otro":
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
       · «bordado»: parche de 11 × 7 cm (9 × 5.7 en ellas) ceñido a la prenda sobre el pecho izquierdo;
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
    baja, lado = p.get("pecho", (0.120 if mujer else 0.128, 0.074 if mujer else 0.086))

    def de_frente(x, z):
        loc, nor, cara, _ = arbol.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)))
        return loc, nor, cara
    # ── bordado ──
    cols, filas = 8, 5
    an, al = (q * (0.82 if mujer else 1.0) for q in BORDADO_M)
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
        zc = p.get("cintura_z", p.get("_cintura", 0) - 0.007 if p.get("_cintura") else mejor[1] if mejor else pel.z + 0.12)
        alto = 0.030
        verts, pesos_v, caras, uvs = [], [], [], []
        for j, (dz, sale) in enumerate(((-alto / 2, 0.0050), (0.0, 0.0085), (alto / 2, 0.0110))):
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


# ───────────────────────────────── acabado: sombra propia y pelo peinado ─────────────────────────────────

def _direcciones(n, semilla=3):
    r = np.random.RandomState(semilla)
    i = np.arange(n) + 0.5
    phi, z = math.pi * (1 + 5 ** 0.5) * i + r.rand(), 1 - i / n
    s = np.sqrt(1 - z * z)
    return np.stack([np.cos(phi) * s, np.sin(phi) * s, z], 1)


def sombra_propia(malla, rayos=26, lejos=0.32):
    """Oclusión ambiental por vértice (0..1), en la pose de reposo: bajo el mentón, detrás del pelo, en las
    axilas, bajo el dobladillo de la blusa, en los pliegues de la falda. El pelo tapa a medias."""
    from mathutils.bvhtree import BVHTree
    me = malla.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    nP = len(me.polygons)
    lv = np.zeros(nP * 3, np.int64)
    me.loops.foreach_get("vertex_index", lv)
    cn = np.zeros(nP * 9, np.float32)
    me.corner_normals.foreach_get("vector", cn)
    cn = cn.reshape(-1, 3)
    mi = np.zeros(nP, np.int64)
    me.polygons.foreach_get("material_index", mi)
    nm = [m.name.split(".")[0] for m in me.materials]
    es_pelo = np.array([k == "pelo" for k in nm])[mi]
    chapa = np.array([k in ("placa", "bordado") for k in nm])[mi]
    N = np.zeros_like(co)
    np.add.at(N, lv, cn)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    tri = [tuple(int(x) for x in t) for t in lv.reshape(-1, 3)]
    vs = [Vector(c) for c in co]
    solido = BVHTree.FromPolygons(vs, [t for t, a, b in zip(tri, es_pelo, chapa) if not a and not b])
    pelo = BVHTree.FromPolygons(vs, [t for t, a in zip(tri, es_pelo) if a]) if es_pelo.any() else None
    D = _direcciones(rayos)
    ao = np.ones(len(co))
    vp, vc = np.zeros(len(co), bool), np.zeros(len(co), bool)
    vc[lv.reshape(-1, 3)[np.array([k in ("cuerpo", "cabeza") for k in nm])[mi]]] = True      # en la piel, cabeza y cuerpo se enciman
    vp[lv.reshape(-1, 3)[es_pelo]] = True
    memo = {}
    for i in range(len(co)):
        n = N[i]
        if not n.any():
            continue
        k = (tuple(np.round(co[i], 4)), tuple(np.round(n, 1)))
        if k in memo:
            ao[i] = memo[k]
            continue
        t = np.cross(n, (0, 0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0, 0))
        t /= np.linalg.norm(t)
        b = np.cross(n, t)
        o = Vector(co[i] + n * (0.008 if vc[i] else 0.0025))
        luz = 0.0
        for d in D:
            v = Vector(t * d[0] + b * d[1] + n * d[2])
            _, _, _, di = solido.ray_cast(o, v, lejos)
            q = 1.0 if di is None else 0.25 * _sube(0.0, lejos, di) + 0.75 * _sube(0.02, lejos, di)
            if pelo is not None and q > 0 and co[i, 2] > 1.25:
                _, _, _, dp = pelo.ray_cast(o, v, 0.20)
                if dp is not None:
                    q *= 0.62 if not vp[i] else 0.80
            luz += q
        ao[i] = memo[k] = luz / len(D)
    t = lv.reshape(-1, 3)[es_pelo]
    if len(t):                                               # en la melena la sombra corre sin escalones entre tarjetas
        for _ in range(4):
            S, c = np.zeros(len(co)), np.zeros(len(co))
            for a, b in ((0, 1), (1, 2), (2, 0), (1, 0), (2, 1), (0, 2)):
                np.add.at(S, t[:, a], ao[t[:, b]])
                np.add.at(c, t[:, a], 1)
            m = vp & (c > 0)
            ao[m] = 0.4 * ao[m] + 0.6 * S[m] / c[m]
    return np.clip(ao, 0, 1)


def peina(p, malla, ojos):
    """Pelo de tarjetas: normales de volumen (casco redondeado; las tarjetas sueltas daban parches claros y
    oscuros) y, por vértice, la dirección de la hebra medida en su propia textura («_HEBRA») para que el
    brillo corra a lo largo del mechón. Las pestañas se tratan aparte. Devuelve (hebra, es_pestaña)."""
    me = malla.data
    nV, nP = len(me.vertices), len(me.polygons)
    H = np.zeros((nV, 3))
    nm = [m.name.split(".")[0] for m in me.materials]
    if "pelo" not in nm:
        return H, np.zeros(nV, bool)
    co = np.zeros(nV * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    lv = np.zeros(nP * 3, np.int64)
    me.loops.foreach_get("vertex_index", lv)
    tv = lv.reshape(-1, 3)
    uv = np.zeros(nP * 6)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 3, 2)
    mi = np.zeros(nP, np.int64)
    me.polygons.foreach_get("material_index", mi)
    f = np.nonzero(mi == nm.index("pelo"))[0]
    # orientación de los mechones en la imagen (tensor de estructura)
    im = Image.open(textura_de(p, "opacity")).convert("RGBA").resize((1024, 1024), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    g = a[..., :3].mean(2) * a[..., 3]
    gy, gx = np.gradient(g)
    n = 256
    red = lambda q: q.reshape(n, 4, n, 4).mean((1, 3))
    Jxx, Jyy, Jxy = red(gx * gx), red(gy * gy), red(gx * gy)
    c = tv[f]
    U = uv[f] % 1.0
    ctr = U.mean(1)
    ix, iy = np.clip((ctr[:, 0] * n).astype(int), 1, n - 2), np.clip(((1 - ctr[:, 1]) * n).astype(int), 1, n - 2)
    s = lambda J: sum(J[iy + dy, ix + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
    ang = 0.5 * np.arctan2(2 * s(Jxy), s(Jxx) - s(Jyy)) + math.pi / 2            # a lo largo de la hebra (x der., y abajo)
    d2 = np.stack([np.cos(ang), -np.sin(ang)], 1)                                 # en UV (v hacia arriba)
    e1, e2 = co[c[:, 1]] - co[c[:, 0]], co[c[:, 2]] - co[c[:, 0]]
    u1, u2 = uv[f][:, 1] - uv[f][:, 0], uv[f][:, 2] - uv[f][:, 0]
    det = u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0]
    det = np.where(np.abs(det) < 1e-9, 1e-9, det)
    A_ = (d2[:, 0] * u2[:, 1] - d2[:, 1] * u2[:, 0]) / det
    B_ = (u1[:, 0] * d2[:, 1] - u1[:, 1] * d2[:, 0]) / det
    T = e1 * A_[:, None] + e2 * B_[:, None]
    T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
    T *= np.where(T[:, 2] > 0, -1, 1)[:, None]                                    # de la raíz a la punta: hacia abajo
    for k in range(3):
        np.add.at(H, c[:, k], T)
    ln = np.linalg.norm(H, axis=1, keepdims=True)
    H = np.where(ln > 1e-6, H / np.maximum(ln, 1e-9), np.array([0, 0, -1.0]))
    # volumen: casco de la cabeza y, abajo de la quijada, columna
    ce = np.mean([co[o].mean(0) for o in ojos if len(o)], 0)
    centro = np.array([ce[0], ce[1] + 0.085, ce[2] + 0.015])
    vs = np.unique(c)
    pesta = np.zeros(nV, bool)
    for o in ojos:
        if len(o):
            pesta[vs] |= (np.linalg.norm(co[vs] - co[o].mean(0), axis=1) < 0.026) & (co[vs, 1] < co[o].mean(0)[1])
    q = co[vs] - centro
    q[:, 2] = np.where(q[:, 2] < 0, q[:, 2] * 0.18, q[:, 2] * 0.9)
    q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
    fn = np.cross(e1, e2)
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
    fuera = np.zeros((nV, 3))
    esf = np.zeros((nV, 3))
    esf[vs] = q
    signo = np.sign((fn * esf[c].mean(1)).sum(1))
    for k in range(3):
        np.add.at(fuera, c[:, k], fn * signo[:, None])
    fuera /= np.maximum(np.linalg.norm(fuera, axis=1, keepdims=True), 1e-9)
    NN = esf * 0.72 + fuera * 0.28
    NN[pesta] = np.array([0, -0.8, 0.6])
    NN /= np.maximum(np.linalg.norm(NN, axis=1, keepdims=True), 1e-9)
    cn = np.zeros(nP * 9, np.float32)
    me.corner_normals.foreach_get("vector", cn)
    cn = cn.reshape(-1, 3, 3)
    cn[f] = NN[c]
    me.normals_split_custom_set(cn.reshape(-1, 3).tolist())
    me.update()
    return H, pesta


def quita_ocultas(p, arm, malla):
    """Fuera lo que nunca se ve: el interior de la boca (va cerrada) y la piel o tela atrapada bajo otra capa
    (a menos de 5 cm por los dos lados en todas direcciones). Baja triángulos sin cambiar la silueta."""
    from mathutils.bvhtree import BVHTree
    W, nombres = pesos(malla, arm)
    clase, d = datos_de(malla)
    co, tv = d["co"], d["tv"]
    mats = np.array(d["mats"], dtype=object)[d["mi"]]
    boca = np.zeros(len(tv), bool)
    boca[caras_boca_ojo(d)] = True
    ojo = W[:, [nombres.index("Bip01 LEye"), nombres.index("Bip01 REye")]].max(1)[tv].max(1) > 0.5
    fuera = boca & ~ojo
    cb = co[tv].mean(1)
    labio = cb[(mats == "head") & ~boca & (np.abs(cb[:, 0]) < 0.015) & (np.abs(cb[:, 2] - np.median(cb[fuera][:, 2])) < 0.012)] if fuera.any() else cb[:0]
    if len(labio) and not p.get("sin_fondo"):                                           # se queda el fondo justo detrás de los labios (va oscuro): si no, por la rendija se veía el cielo
        fuera &= cb[:, 1] > labio[:, 1].min() + 0.020
    solido = np.nonzero(~np.isin(mats, ("opacity",)) & ~fuera)[0]
    arbol = BVHTree.FromPolygons([Vector(c) for c in co], [tuple(int(x) for x in t) for t in tv[solido]])
    D = np.concatenate([_direcciones(26), _direcciones(26, 5) * [1, 1, -1]])
    z_c = arm.data.bones["Bip01 Neck"].head_local[2] if "Bip01 Neck" in arm.data.bones else 1.5
    cuello = (mats == "head") & (co[tv][:, :, 2].max(1) > z_c - 0.05)      # el cuello se queda: tras las solapas se abrían rendijas
    piel = np.isin(mats, ("body", "head")) & ~ojo & ~boca & ~cuello
    if p.get("_ruedo"):                                      # el muslo dentro del short se queda: sentado, se ve por el ruedo
        piel &= ~((W[:, [i for i, k in enumerate(nombres) if k.endswith("Thigh")]].sum(1)[tv].min(1) > 0.6) & (cb[:, 2] > p["_ruedo"] - 0.02))
    fondo = (np.array([cb[(mats == "head") & (np.abs(cb[:, 0]) < 0.012)][:, 0].mean(), labio[:, 1].min() + 0.017, np.median(labio[:, 2])]), d["tuv"][np.nonzero(boca & ~ojo)[0][0]].mean(0), cb[(mats == "head") & ~boca & ~ojo & (np.abs(cb[:, 2] - np.median(labio[:, 2])) < 0.012)]) if len(labio) else None
    for f in np.nonzero(piel)[0]:
        P = co[tv[f]]
        n = np.cross(P[1] - P[0], P[2] - P[0])
        n /= max(np.linalg.norm(n), 1e-12)
        ve = False
        for b in ((1 / 3, 1 / 3, 1 / 3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)):
            q = Vector(np.array(b) @ P + n * 0.0004)
            for v in D:
                if v @ n < 0.05:
                    continue
                if arbol.ray_cast(q, Vector(v), 0.05)[0] is None:
                    ve = True
                    break
            if ve:
                break
        fuera[f] = not ve
    import bmesh
    me = malla.data
    cn = np.zeros(len(tv) * 9, np.float32)
    me.corner_normals.foreach_get("vector", cn)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[int(i)] for i in np.nonzero(fuera)[0]], context="FACES")
    bm.to_mesh(me)
    bm.free()
    me.normals_split_custom_set(cn.reshape(-1, 9)[~fuera].reshape(-1, 3).tolist())
    me.update()
    if fondo:                                                # un velo oscuro detrás de los labios: al hablar no se ve a través de la cabeza
        (x, y, z), uv, labio_ = fondo
        mx = 0.029                                           # llega un poco más allá de la comisura y ahí va 7 mm por dentro de la mejilla
        yc = max(q[:, 1].min() for q in (labio_[np.abs(labio_[:, 0] - x - s_ * mx) < 0.006] for s_ in (1, -1)) if len(q)) + 0.007
        q = [(x - 0.017, y + 0.014, z - 0.017), (x, y + 0.004, z - 0.019), (x + 0.017, y + 0.014, z - 0.017), (x - mx, max(yc, y), z + 0.007), (x, y, z + 0.008), (x + mx, max(yc, y), z + 0.007)]
        cs = [(0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4)]
        mat_c = [m for m in me.materials if m.name.split(".")[0].endswith("head")][0]
        clase_, n0 = me.attributes["clase"], len(me.polygons)
        _agrega(malla, q, cs, [[uv + np.array([0.001 * (k % 2), 0.001 * (k // 2)]) for k in range(3)] for _ in cs], [{"Bip01 Head": 1.0}] * 6, mat_c)
    return int(fuera.sum())


def acaba(p, malla, ojos, labios=None):
    """Última mano sobre la malla en reposo: peinado y sombra propia. Guarda «_HEBRA» y multiplica la z de «_ZONA»."""
    me = malla.data
    nV = len(me.vertices)
    H, pesta = peina(p, malla, ojos)
    ao = sombra_propia(malla)
    if p.get("_cintura"):                                    # lo fajado no oscurece la blusa que sí se ve
        co = np.zeros(nV * 3)
        me.vertices.foreach_get("co", co)
        z = co[2::3]
        ao = np.where((z < p["_cintura"] + 0.02) & (z > p["_cintura"] - 0.14), np.maximum(ao, 0.72), ao)
    if labios is not None:
        ao = np.maximum(ao, 0.62 * labios)
    at = me.attributes.get("_ZONA") or me.attributes.new("_ZONA", "FLOAT_VECTOR", "POINT")
    Z = np.zeros(nV * 3, np.float32)
    at.data.foreach_get("vector", Z)
    Z = Z.reshape(-1, 3)
    Z[:, 2] *= np.clip(0.18 + 0.95 * ao, 0, 1)
    Z[pesta, 0], Z[pesta, 2] = 1.0, 1.0                    # en el pelo, x marca pestaña
    at.data.foreach_set("vector", Z.ravel())
    ah = me.attributes.new("_HEBRA", "FLOAT_VECTOR", "POINT")
    ah.data.foreach_set("vector", H.astype(np.float32).ravel())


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
    _pon_gestos(me, np.einsum("vij,gvj->gvi", Mv[:, :3, :3], _lee_gestos(me)))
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


def _gira(eje, grados):
    return Matrix.Rotation(math.radians(grados), 3, eje)


def relaja(p, arm, R, pos):
    """Postura de descanso para «quieto»: el clip de Rocketbox deja las piernas abiertas y los brazos separados,
    como maniquí. Peso sobre una pierna (cadera ladeada), la otra floja con la rodilla suelta y el pie apenas
    adelante, hombros caídos, brazos junto al cuerpo con el codo algo flexionado y la mano colgando. Los pies se
    resuelven con cinemática inversa de dos huesos; R (mundo) y pos (pelvis) son de un cuadro del clip."""
    R = {b: m.copy() for b, m in R.items()}
    hu = arm.data.bones
    des = lambda a, b: hu[a].matrix_local.to_3x3().inverted() @ (hu[b].head_local - hu[a].head_local)
    semilla = sum(ord(c) * (i + 3) for i, c in enumerate(p["id"]))
    s = 1 if semilla % 2 else -1                                     # pierna que carga: +1 izquierda
    var = lambda j, a: a * (((semilla * (j + 7)) % 11) / 10.0 - 0.5)   # variación por persona, −a/2…a/2
    mujer = p["sexo"] == "f"
    pos = Vector(pos)
    pies = {}
    for l, sx in (("i", 1), ("d", -1)):
        cad = pos + R["pelvis"] @ des("pelvis", "muslo_" + l)
        rod = cad + R["muslo_" + l] @ des("muslo_" + l, "pierna_" + l)
        pies[l] = rod + R["pierna_" + l] @ des("pierna_" + l, "pie_" + l)
    carga, floja = ("i", "d") if s > 0 else ("d", "i")
    ab = 0.80 if mujer else 0.62
    pies[carga].x = pos.x + (pies[carga].x - pos.x) * ab * 0.86
    pies[floja].x = pos.x + (pies[floja].x - pos.x) * ab * 1.08
    pies[floja].y -= 0.050 + var(1, 0.03)
    pies[carga].y += 0.012
    pos.x += s * 0.020
    R["pelvis"] = _gira("Y", -s * (2.6 if mujer else 1.8)) @ _gira("Z", s * 3.0) @ R["pelvis"]
    des_c = des("pelvis", "muslo_" + carga)
    l1, l2 = des("muslo_i", "pierna_i").length, des("pierna_i", "pie_i").length
    for _ in range(4):                                               # la pierna que carga, casi recta
        d = (pos + R["pelvis"] @ des_c - pies[carga]).length
        pos.z -= d - 0.9965 * (l1 + l2)
    for l, sx in (("i", 1), ("d", -1)):
        cad = pos + R["pelvis"] @ des("pelvis", "muslo_" + l)
        v = pies[l] - cad
        d = min(v.length, 0.9985 * (l1 + l2))
        u = v.normalized()
        polo = Vector((sx * (0.22 if l == floja else 0.10), -1.0, 0))
        polo = (polo - u * polo.dot(u)).normalized()
        c = max(-1.0, min(1.0, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))
        t = u * c + polo * math.sqrt(1 - c * c)
        g = (pies[l] - (cad + t * l1)).normalized()
        for b, h, nuevo in (("muslo_" + l, "pierna_" + l, t), ("pierna_" + l, "pie_" + l, g)):
            R[b] = (R[b] @ des(b, h)).rotation_difference(nuevo).to_matrix() @ R[b]
        for b in ("pie_" + l, "punta_" + l):
            R[b] = _gira("Z", sx * (7.0 if l == floja else 3.0)) @ R[b]
    # tronco: el hombro del lado que carga baja un poco y la cabeza compensa
    R["columna"] = _gira("Y", -s * 0.8) @ R["columna"]
    ladeo = _gira("Y", s * 1.6)
    for b in ("columna2", "clavicula_i", "clavicula_d"):
        R[b] = ladeo @ R[b]
    R["cuello"] = _gira("Y", s * 0.6) @ R["cuello"]
    R["cabeza"] = _gira("Y", -s * (1.6 if mujer else 0.8)) @ _gira("Z", var(3, 5.0)) @ R["cabeza"]
    junta = 0.5 if p.get("falda") else 3.0 if mujer else 7.5
    for l, sx in (("i", 1), ("d", -1)):
        R["clavicula_" + l] = _gira("Y", sx * (2.0 if mujer else 3.0)) @ R["clavicula_" + l]
        codo = 9.0 + (4.0 if l == floja else 0.0) + var(4 + sx, 4.0)
        br = _gira("X", 3.0 + var(6 + sx, 3.0)) @ _gira("Y", sx * junta)
        R["brazo_" + l] = br @ R["brazo_" + l]
        an = _gira("X", -codo) @ _gira("Y", sx * (junta + 1.5))
        R["antebrazo_" + l] = an @ R["antebrazo_" + l]
        R["mano_" + l] = _gira("X", -codo * 0.35) @ _gira("Y", sx * (junta + 4.0)) @ R["mano_" + l]
    return R, pos


def crea_accion(arm, malla, nombre, clip, k, quita_avance, postura=None):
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
        if postura:
            R, pos[i] = postura(arm, R, pos[i])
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


def parchea_glb(ruta, colores, alfa, fin, lentes=None, reves=()):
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
        interno = m["name"].split(".")[0]
        nombre = m["name"] = _limpio(interno)
        pbr = m["pbrMetallicRoughness"] = {"metallicFactor": 0.0}
        color, normal, mr = TEXTURAS_DE.get(interno, (None, None, None))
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
        m["doubleSided"] = nombre in alfa or nombre == "cristal" or interno != nombre or nombre in reves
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
            if nm in ("placa", "bordado", "armazon", "cristal"):
                pr["attributes"].pop("_ZONA", None)
            if nm != "pelo":
                pr["attributes"].pop("_HEBRA", None)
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
    # gestos: los atributos _G0… pasan a «morph targets» dispersos (sólo los vértices que se mueven)
    gestos = {}
    for im_, me in enumerate(js.get("meshes", [])):
        for ip, pr in enumerate(me["primitives"]):
            ga = [pr["attributes"].pop("_G%d" % j, None) for j in range(len(N_GESTOS))]
            if any(g is not None for g in ga):
                D_ = []
                for g in ga:
                    ac = js["accessors"][g]
                    bv = js["bufferViews"][ac["bufferView"]]
                    paso = bv.get("byteStride", 12)
                    v_ = np.ndarray((ac["count"], 3), "<f4", bin0, bv.get("byteOffset", 0) + ac.get("byteOffset", 0), (paso, 4))
                    D_.append(np.stack([v_[:, 0], v_[:, 2], -v_[:, 1]], 1))       # Blender (Z arriba) → glTF (Y arriba)
                gestos[(im_, ip)] = D_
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
    nulos = {}
    for im_, me in enumerate(js.get("meshes", [])):
        me.pop("extras", None)
        if not any(k[0] == im_ for k in gestos):
            continue
        me["weights"], me["extras"] = [0.0] * len(N_GESTOS), {"targetNames": list(N_GESTOS)}
        for ip, pr in enumerate(me["primitives"]):
            n_v = js["accessors"][acc_mapa[pr["attributes"]["POSITION"]]]["count"]
            pr["targets"] = []
            for D_ in gestos.get((im_, ip)) or [np.zeros((n_v, 3), np.float32)] * len(N_GESTOS):
                i_ = np.nonzero(np.abs(D_).max(1) > 6e-5)[0]
                if not len(i_):
                    if n_v not in nulos:
                        nulos[n_v] = len(accs)
                        accs.append({"componentType": 5126, "count": n_v, "type": "VEC3", "min": [0.0] * 3, "max": [0.0] * 3})
                    pr["targets"].append({"POSITION": nulos[n_v]})
                    continue
                v_ = D_[i_].astype("<f4")
                lo, hi = np.minimum(v_.min(0), 0) if len(i_) < n_v else v_.min(0), np.maximum(v_.max(0), 0) if len(i_) < n_v else v_.max(0)
                for datos_ in (i_.astype("<u2").tobytes(), v_.tobytes()):
                    while len(nuevo) % 4:
                        nuevo.append(0)
                    vistas.append({"buffer": 0, "byteOffset": len(nuevo), "byteLength": len(datos_)})
                    nuevo += datos_
                pr["targets"].append({"POSITION": len(accs)})
                accs.append({"componentType": 5126, "count": n_v, "type": "VEC3", "min": [float(x) for x in lo], "max": [float(x) for x in hi],
                             "sparse": {"count": len(i_), "indices": {"bufferView": len(vistas) - 2, "componentType": 5123}, "values": {"bufferView": len(vistas) - 1}}})
    for me in js.get("meshes", []):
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
    os.makedirs(os.path.join(TMP, "sin_comprimir"), exist_ok=True)      # Blender no lee la malla comprimida: la validación abre esta copia
    shutil.copyfile(ruta, os.path.join(TMP, "sin_comprimir", os.path.basename(ruta)))
    glb.comprime(ruta)
    return js


def construye(p, canon, depura=False):
    """Construye el GLB de una persona. Devuelve su ficha para gente.json."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    p = dict(p)
    p.setdefault("tipo", "ella" if p["sexo"] == "f" else "marcado" if p["id"] in MARCADOS else "suave")
    arm, malla = compone(p)
    sc = bpy.context.scene
    embellece(p, arm, malla)
    quita_ocultas(p, arm, malla)
    if p.get("uniforme"):
        pon_insignias(p, arm, malla)
    W, nombres = pesos(malla, arm)
    clase, datos = datos_de(malla)
    datos["partes"] = escultura.partes_de(W, nombres)
    datos["ojo"] = W[:, [nombres.index("Bip01 LEye"), nombres.index("Bip01 REye")]].max(1)[datos["tv"]].min(1) > 0.5
    rutas, fin = texturas(p, clase, datos, depura)
    if p.get("uniforme"):
        fin["bordado"] = textura_bordado(os.path.join(TMP, "bordado.png"))
    ojos = marca_zonas(malla, W, nombres, datos)
    labios = np.clip(1.6 * W[:, [i for i, q in enumerate(nombres) if "Lip" in q or "Mouth" in q]].sum(1), 0, 1)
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
    acaba(p, malla, ojos, labios)
    cierra_cabeza(p, malla, fin)
    a_q, n_q = crea_accion(arm, malla, "quieto", qui, k, False, lambda a, R, q: relaja(p, a, R, q))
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
    materiales = list(dict.fromkeys(_limpio(n) for n in materiales))
    colores = {n: hexa_lineal(COLORES_DEPURA[n] if depura else p["colores"][n])
               for n in materiales if n in p["colores"]}
    for n in ("bordado", "vivo"):
        if n in materiales:
            colores[n] = hexa_lineal(p["colores"].get("vivo", "bronce"))
    alfa = [n for n in materiales if n == "pelo"]
    js = parchea_glb(ruta, colores, alfa, fin, lentes=p.get("lentes"), reves=("pantalon",) if p.get("_ruedo") else ())     # el short se ve por dentro
    tris = len(me.polygons)
    ficha = dict(
        id=p["id"], archivo=p["id"] + ".glb", sexo=p["sexo"], rol=p["rol"], altura=round(altura, 3),
        descripcion=p["nota"], materiales=materiales,
        tintables={n: hexa(p["colores"][n]) for n in materiales if n in p["colores"] and n not in PIEZAS},
        prenda="vestido" if p["sup"] == p["inf"] else p["sup"] + "+" + p["inf"],
        uniforme=bool(p.get("uniforme")), vivo=hexa(p["colores"]["vivo"]) if "vivo" in p["colores"] else None,
        piezas=[n for n in materiales if n in PIEZAS] + (["lentes"] if lentes else []),
        gestos=list(N_GESTOS), lentes=p.get("lentes"), tipo=p["tipo"], playa=bool(p.get("playa")), barba=bool(p.get("barba") or p.get("barba3")), tela=p.get("tela") or {},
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
        _posa_glb(os.path.join(TMP, "sin_comprimir", f["archivo"]), "caminar", 0.12 + 0.5 * (i % 2), x + fila * LEJOS,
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
    ruta = os.path.join(TMP, "sin_comprimir", ficha["archivo"])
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
    ruta = os.path.join(TMP, "sin_comprimir", ficha["archivo"])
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
        paleta=PALETA, marca=MARCA, molde="web/mundo/js/gente/molde_gente.js",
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
               "Los morph targets de la cara (parpadeo, sonrisa, cejas, boca, mira_x, mira_y) se mueven solos; "
               "gesto(obj, {habla, sonrisa, cejas, boca}) los pide desde fuera. "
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
         "cabezas, prendas y piernas combinadas entre avatares, faldas hechas por código, retoque de rostro y figura (malla), piel emparejada, maquillaje, cejas y",
         "barba pintados sobre la textura, ropa entallada, costuras dibujadas, expresión de reposo y seis gestos mezclados de",
         "las claves faciales de los archivos `*_facial.fbx`, y clips remuestreados (caminata en el sitio a %.1f m/s)." % VELOCIDAD,
         "",
         "Hechos aquí por código (no vienen de terceros): el parche bordado «%s», la placa del" % MARCA,
         "nombre, el cinturón del uniforme y los anteojos. El bordado es un dibujo rasterizado con las",
         "tipografías **Caladea** (SIL OFL 1.1) e **Inter** (SIL OFL 1.1); no se redistribuyen las fuentes.",
         "",
         "| Archivo | Cabeza y pelo | Otras piezas (prenda de arriba, de abajo, piernas y calzado) | Licencia |",
         "|---|---|---|---|"]
    quien = {p["id"]: p for p in PERSONAS}
    for f in fichas:
        p = quien[f["id"]]
        otras = sorted(set(_fuente(p.get(k), p["sexo"]) for k in ("arriba", "abajo", "pies", "pelo") if p.get(k)))
        L.append("| `%s` (%s) | `%s` | %s | MIT |" % (f["archivo"], "personal" if f["rol"] == "staff" else "huésped",
                                                    f["fuente"].replace("Microsoft-Rocketbox/", ""),
                                                    ", ".join("`%s`" % q for q in otras) or "—"))
    L += ["",
          "| Clip | Archivo de origen (`Assets/Animations/…`) | Licencia |",
          "|---|---|---|"]
    for sexo, d in CLIPS.items():
        for nombre, r in d.items():
            L.append("| `%s` (%s) | `%s` | MIT |" % (nombre, "mujeres" if sexo == "f" else "hombres", r.replace(ANIM, "")))
    L += ["",
          "La idea del parpadeo, los saltos de ojos y el contacto visual de `web/mundo/js/gente/molde_gente.js` sigue a **Avatar",
          "Studio** (Copyright (c) 2026 Rohit Biradar, licencia MIT); el código está escrito aquí, no copiado.",
          "",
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


def en_paralelo(args, solo):
    """--a-la-vez 4: cada persona en su propio proceso, cuatro a la vez, y al final junta las fichas en gente.json.
    --junta: sólo junta (tras rehacer a algunos con --solo). Las demás fichas salen de la vuelta anterior."""
    from concurrent.futures import ThreadPoolExecutor
    ids = [p["id"] for p in PERSONAS if not solo or p["id"] in solo]
    if "--a-la-vez" in args:
        descarga([p for p in PERSONAS if p["id"] in ids]) if "--sin-descarga" not in args else None

        def una(i):
            r = subprocess.run([sys.executable, os.path.abspath(__file__), "--solo", i, "--sin-hojas", "--sin-descarga"], capture_output=True, text=True)
            linea = [q for q in r.stdout.splitlines() if q.startswith(("✓ " + i, "!"))]
            print("\n".join(linea) if r.returncode == 0 else "✗ %s\n%s" % (i, "\n".join((r.stdout + r.stderr).splitlines()[-6:])), flush=True)
            return r.returncode == 0
        with ThreadPoolExecutor(int(args[args.index("--a-la-vez") + 1])) as ex:
            if not all(ex.map(una, ids)):
                sys.exit("hubo personas que no salieron: gente.json se queda como estaba")
    q = []
    for p in PERSONAS:
        with open(os.path.join(TMP, "fichas", p["id"] + ".json")) as f:
            q.append(json.load(f))
    escribe_json([k["ficha"] for k in q], q[-1]["huesos"])
    escribe_creditos([k["ficha"] for k in q], REPO_COMMIT)
    print("listo: %d personas en gente.json" % len(q))


def main():
    args = sys.argv[1:]
    solo = None
    if "--solo" in args:
        solo = args[args.index("--solo") + 1].split(",")
    depura = "--depura" in args
    if "--junta" in args or "--a-la-vez" in args:
        return en_paralelo(args, solo)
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
        os.makedirs(os.path.join(TMP, "fichas"), exist_ok=True)
        if not depura:
            with open(os.path.join(TMP, "fichas", p["id"] + ".json"), "w") as f:
                json.dump(dict(ficha=ficha, huesos=huesos), f)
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
