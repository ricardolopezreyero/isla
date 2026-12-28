# RLR · Isla La Encantada — Ricardo López Reyero
"""Recetas de los dos avatares base (paso 1 del generador): UN hombre y UNA mujer.

Cada receta son PARÁMETROS sobre la base humana de MakeHuman/MPFB (macros + «targets» de detalle),
más elecciones de piel, ojos, cabello, ropa y rasgo distintivo. No hay geometría hecha a mano.
Los «targets» son los deslizadores oficiales de MakeHuman (lista completa: `<mpfb2>/src/mpfb/data/targets`).
Personas originales: ninguna receta parte de fotos ni de nadie real.
"""
_RLR = "Ricardo López Reyero"


def par(nombre, w):
    """Un target que existe como l-… y r-… (ojos, mejillas)."""
    return [("l-" + nombre, w), ("r-" + nombre, w)]


MUJER = dict(
    nombre="mujer", sexo="f", edad_aparente=28, estatura=1.76,
    macro=dict(gender=0.0, age=0.52, muscle=0.58, weight=0.40, proportions=1.0, height=0.62, cupsize=0.56,
               firmness=0.92, race=dict(caucasian=0.62, asian=0.20, african=0.18)),
    detalles=[
        # cabeza y mandíbula: óvalo con pómulos altos, mandíbula fina, mentón delicado
        ("head-oval", 0.80), ("head-invertedtriangular", 0.45), ("head-fat-decr", 0.50), ("head-age-decr", 0.15),
        ("head-scale-horiz-decr", 0.48),
        *par("cheek-bones-incr", 0.70), *par("cheek-volume-decr", 0.42), *par("cheek-trans-up", 0.35),
        ("chin-width-decr", 0.55), ("chin-height-decr", 0.20), ("chin-bones-decr", 0.45), ("chin-prominent-incr", 0.10),
        ("chin-jaw-drop-decr", 0.35),
        # ojos grandes, almendrados, comisura externa elevada
        *par("eye-scale-incr", 0.85), *par("eye-corner1-up", 0.48),
        *par("eye-trans-in", 1.45),
        *par("eye-bag-decr", 0.8), *par("eye-eyefold-angle-up", 0.30), *par("eye-trans-up", 0.10),
        ("eyebrows-angle-up", 0.35), ("eyebrows-trans-up", 0.15),
        # nariz recta y fina, punta definida
        ("nose-scale-horiz-decr", 0.40), ("nose-width1-decr", 0.45), ("nose-width2-decr", 0.40), ("nose-width3-decr", 0.35),
        ("nose-point-up", 0.22), ("nose-point-width-decr", 0.35), ("nose-nostrils-width-decr", 0.35),
        ("nose-volume-decr", 0.25), ("nose-scale-vert-decr", 0.32), ("nose-hump-decr", 0.3), ("nose-flaring-decr", 0.3),
        # labios carnosos en proporción natural
        ("mouth-upperlip-volume-incr", 0.22), ("mouth-lowerlip-volume-incr", 0.12), ("mouth-upperlip-height-incr", 0.12),
        ("mouth-lowerlip-height-incr", 0.10), ("mouth-cupidsbow-incr", 0.40), ("mouth-scale-horiz-incr", 0.05),
        ("mouth-angles-up", 0.45), ("mouth-philtrum-volume-incr", 0.2),
        # cuello y cuerpo: cintura definida, piernas largas, glúteo firme
        ("neck-scale-horiz-decr", 0.50), ("neck-scale-depth-decr", 0.30), ("measure-neck-height-incr", 0.08),
        ("measure-hips-circ-decr", 0.22), ("stomach-tone-incr", 0.8),
        ("buttocks-volume-incr", 0.30), ("measure-upperleg-height-incr", 0.35), ("measure-lowerleg-height-incr", 0.35),
        ("measure-shoulder-dist-incr", 0.15), ("measure-bust-circ-incr", 0.05),
        # asimetría natural (1–2 %)
        ("asym-eye-2-l", 0.10), ("asym-mouth-1-r", 0.10), ("asym-nose-2-l", 0.08), ("asym-brown-1-r", 0.10),
    ],
    piel=dict(mhmat=("skins", "young_caucasian_female", "young_caucasian_female.mhmat"),
              tono=(0.80, 0.56, 0.43), gamma=1.05, saturacion=1.18),
    maquillaje="natural",               # natural luminoso
    rasgo="pecas",                      # rasgo distintivo: pecas sutiles
    ojos=dict(color="esmeralda", semilla=11),
    cejas=dict(asset="eyebrow001", tono=(0.15, 0.08, 0.05)),
    pestanas="eyelashes02",
    pelo=dict(asset="long01", tono="cobrizo", mechones="rubio_miel", volumen=1.0, lacio=True, puntas=0.0),
    ropa=[
        dict(asset="female_casualsuit02", partes="resort_mujer"),
        dict(asset="shoes05", partes="tenis_blancos"),
    ],
    atuendo="día a día: camiseta entallada marfil, short de mezclilla clara y tenis blancos",
)

HOMBRE = dict(
    nombre="hombre", sexo="m", edad_aparente=31, estatura=1.89,
    macro=dict(gender=1.0, age=0.55, muscle=0.62, weight=0.50, proportions=1.0, height=0.66, cupsize=0.5,
               firmness=0.5, race=dict(caucasian=0.78, asian=0.12, african=0.10)),
    detalles=[
        # cabeza: mandíbula angular y marcada, mentón firme, pómulos altos
        ("head-square", 0.20), ("head-rectangular", 0.50), ("head-fat-decr", 0.65), ("head-scale-horiz-decr", 0.30),
        *par("cheek-bones-incr", 0.65), *par("cheek-volume-decr", 0.50), *par("cheek-inner-decr", 0.3),
        ("chin-width-incr", 0.30), ("chin-prominent-incr", 0.35), ("chin-bones-incr", 0.50), ("chin-height-decr", 0.35), ("forehead-scale-vert-incr", 0.42),
        ("chin-cleft-incr", 0.55), ("chin-jaw-drop-incr", 0.20),
        # ojos: mirada profunda; cejas rectas y bajas
        *par("eye-scale-incr", 1.45), *par("eye-corner1-down", 0.12), *par("eye-bag-decr", 0.7), *par("eye-trans-in", 2.0),
        *par("eye-eyefold-down", 0.30), *par("eye-push2-in", 0.30), *par("eye-height2-decr", 0.15),
        ("eyebrows-trans-down", 0.55), ("eyebrows-angle-down", 0.10), ("eyebrows-trans-forward", 0.35),
        # nariz recta, proporcionada, punta definida
        ("nose-hump-decr", 0.3), ("nose-scale-vert-decr", 0.60), ("nose-width2-decr", 0.20), ("nose-width3-decr", 0.15), ("nose-point-width-decr", 0.25),
        ("nose-scale-depth-incr", 0.10), ("nose-flaring-decr", 0.25), ("nose-volume-decr", 0.10),
        # boca definida
        ("mouth-lowerlip-volume-incr", 0.25), ("mouth-upperlip-volume-incr", 0.10), ("mouth-cupidsbow-incr", 0.25),
        ("mouth-scale-horiz-incr", 0.15), ("mouth-angles-up", 0.12),
        # cuello fuerte (no exagerado) y torso en V
        ("measure-neck-circ-incr", 0.15), ("torso-vshape-incr", 0.05), ("measure-waist-circ-incr", 0.12),
        ("torso-muscle-pectoral-incr", 0.40), ("torso-muscle-dorsi-incr", 0.15),
        ("stomach-tone-incr", 0.9), ("measure-upperleg-height-incr", 0.20),
        ("measure-lowerleg-height-incr", 0.20), ("measure-hips-circ-decr", 0.25),
        # asimetría natural
        ("asym-jaw-1-l", 0.08), ("asym-eye-3-r", 0.03), ("asym-nose-1-r", 0.08), ("asym-mouth-2-l", 0.08),
    ],
    piel=dict(mhmat=("skins", "young_caucasian_male", "young_caucasian_male.mhmat"),
              tono=(0.72, 0.52, 0.40), gamma=1.05, saturacion=1.08),
    maquillaje=None,
    barba="tres_dias",
    rasgo="menton_partido",             # rasgo distintivo: mentón partido (target chin-cleft)
    ojos=dict(color="zafiro", semilla=23),
    cejas=dict(asset="eyebrow012", tono=(0.07, 0.045, 0.03)),
    pestanas="eyelashes01",
    pelo=dict(asset="short01", tono="castano_oscuro", mechones=None, volumen=1.0),
    ropa=[
        dict(asset="male_casualsuit01", partes="resort_hombre"),
        dict(asset="shoes04", partes="mocasin"),
    ],
    atuendo="día a día: camisa de lino blanca, pantalón arena y mocasín de piel",
)

RECETAS = {"mujer": MUJER, "hombre": HOMBRE}

# Expresiones como mezcla de unidades faciales (morph targets de MPFB) + targets de detalle.
# Se exportan como blendshapes (morph targets de glTF) en cuerpo, pestañas, cejas y dientes.
EXPRESIONES = {
    # sonrisas de labios cerrados o apenas entreabiertos: las unidades «corner-puller» + «part-later» de la base
    # enseñan la encía inferior y dan mueca; se evita a propósito hasta tener una base con mejores blendshapes
    "media_sonrisa": {"mouth-corner-puller": 0.22, "d:mouth-angles-up": 0.55, "d:mouth-scale-horiz-incr": 0.25,
                      "eye-left-slit": 0.14, "eye-right-slit": 0.14, "d:l-cheek-trans-up": 0.30, "d:r-cheek-trans-up": 0.30},
    "sonrisa": {"mouth-corner-puller": 0.50, "mouth-retraction": 0.15, "d:mouth-angles-up": 0.58,
                "d:mouth-scale-horiz-incr": 0.45, "d:mouth-dimples-in": 0.40, "d:mouth-laugh-lines-in": 0.25,
                "eye-left-slit": 0.36, "eye-right-slit": 0.36, "d:l-cheek-trans-up": 0.75, "d:r-cheek-trans-up": 0.75,
                "d:l-cheek-volume-incr": 0.25, "d:r-cheek-volume-incr": 0.25},
    "parpadeo": {"eye-left-closure": 1.0, "eye-right-closure": 1.0},
    "sorpresa": {"eyebrows-left-up": 0.9, "eyebrows-right-up": 0.9, "eye-left-opened-up": 0.8,
                 "eye-right-opened-up": 0.8, "mouth-open": 0.35},
    "serio": {"eyebrows-left-down": 0.55, "eyebrows-right-down": 0.55, "mouth-compression": 0.25},
    "coqueteo": {"mouth-corner-puller": 0.35, "eyebrows-left-extern-up": 0.5, "eye-right-slit": 0.25,
                 "eye-left-slit": 0.10, "d:mouth-dimples-in": 0.3},
}
