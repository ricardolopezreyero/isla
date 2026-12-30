# RLR · Isla La Encantada — Ricardo López Reyero
# Familia MESA: todo lo que pone un director de alimentos y bebidas de cinco estrellas en el restaurante, los bares
# y la cocina a la vista: cubertería, vajilla, cristalería, mantelería, centros de mesa, servicio, bar, cocina y
# platillos de la carta (web/mundo/datos/menu.json) ya emplatados. Medidas reales en metros.
# Las marcas de las etiquetas son INVENTADAS para la isla.
import contextlib
import math

import numpy as np

import lib
from familias.mesa_formas import _cremallera, _pasa, anillos, canuto, con_aros, con_matiz, cuantos, entre, estrias, facetado, flor, forja, gotas, lados, martillado, ovalo, pano_doblado, perfil, por_curva, redondo, retoca, rotulo, sobrio, tela, vuelta
from lib import PI, Atlas, circulo, fuente, mezcla, objeto, rect_redondo

_RLR = "Ricardo López Reyero"
ATLAS = Atlas("mesa", nitidez=2)
IMP = ATLAS.material


# ── Atlas de impresos: etiquetas, cartas, números de mesa, cuentas ──────────────────────────────────────
# Las celdas miden lo de siempre en el acomodo (nadie se mueve de su lugar), pero se pintan al doble y salen nítidas de cerca. Por eso todo va en
# proporción al ancho de la celda (`u`), nunca en pixeles.
ORO, NOCHE, HUESO = "#b8975a", "#1b2d33", "#f4efe2"


def _letras(d, cx, y, txt, estilo, alto, color, aire=0.0, ancho=None, lado=0):
    """Un renglón con `aire` entre letras (en altos de letra). Si no cabe en `ancho`, se achica. lado: 0 centrado, -1 desde la izquierda, 1 hasta la derecha."""
    while True:
        f = fuente(estilo, max(4, round(alto)))
        mide = sum(d.textlength(c, font=f) for c in txt) + aire * alto * (len(txt) - 1) if aire else d.textlength(txt, font=f)
        if not ancho or mide <= ancho or alto < 6:
            break
        alto *= max(0.6, min(0.97, ancho / mide))
    x = cx - mide / 2 if lado == 0 else (cx if lado < 0 else cx - mide)
    if not aire:
        d.text((x, y), txt, font=f, fill=color)
    else:
        for c in txt:
            d.text((x, y), c, font=f, fill=color); x += d.textlength(c, font=f) + aire * alto
    return alto


def _marco(d, w, h, u, color, orilla=4.0, g=1.0, doble=False):
    d.rectangle([orilla * u, orilla * u, w - orilla * u, h - orilla * u], outline=color, width=max(1, round(g * u)))
    if doble:
        q = orilla + 2.6
        d.rectangle([q * u, q * u, w - q * u, h - q * u], outline=color, width=max(1, round(0.45 * u)))


def _viñeta(d, que, x, y, r, tinta, oro, fondo):
    """El dibujito de cada marca, a línea, en un cuadro de lado 2r."""
    g = max(1, round(r * 0.075))
    L = lambda pts, c=tinta, a=g: d.line([(x + px * r, y + py * r) for px, py in pts], fill=c, width=a, joint="curve")
    P = lambda pts, c=tinta: d.polygon([(x + px * r, y + py * r) for px, py in pts], fill=c)
    O = lambda px, py, q, c=tinta, a=g, lleno=None: d.ellipse([x + (px - q) * r, y + (py - q) * r, x + (px + q) * r, y + (py + q) * r], outline=c, width=a, fill=lleno)
    olas = lambda y0, n, c=tinta, amp=0.07: [L([(-0.95 + 1.9 * i / 40, y0 + k * 0.2 + amp * math.sin(i / 40 * 2 * PI * 3 + k)) for i in range(41)], c) for k in range(n)]
    if que == "volcan":
        P([(-0.9, 0.62), (-0.2, -0.5), (-0.08, -0.38), (0.06, -0.5), (0.2, -0.42), (0.9, 0.62)]); P([(-0.2, -0.5), (-0.08, -0.38), (0.06, -0.5), (0.2, -0.42), (0.36, -0.16), (0.12, -0.05), (0.0, -0.2), (-0.16, -0.02), (-0.38, -0.2)], oro)
        L([(-1, 0.72), (1, 0.72)])
    elif que == "sol_luna":
        O(-0.24, 0, 0.42, oro, g, oro)
        for i in range(16):
            a = 2 * PI * i / 16
            if math.cos(a) < 0.55:
                L([(-0.24 + 0.52 * math.cos(a), 0.52 * math.sin(a)), (-0.24 + (0.72 if i % 2 else 0.84) * math.cos(a), (0.72 if i % 2 else 0.84) * math.sin(a))], oro)
        O(0.36, 0, 0.5, tinta, g, tinta); O(0.56, -0.07, 0.42, fondo, 0, fondo)
    elif que == "agave":
        for i in range(-5, 6):
            a = i * 0.27
            bx, by, s, c = 0.10 * i / 5, 0.55, math.sin(a), math.cos(a)
            largo = 1.25 - 0.045 * i * i * 0.6
            P([(bx - 0.10 * c, by - 0.10 * s), (bx + largo * 0.55 * s - 0.10 * c, by - largo * 0.55 * c - 0.10 * s), (bx + largo * s, by - largo * c), (bx + largo * 0.55 * s + 0.10 * c, by - largo * 0.55 * c + 0.10 * s), (bx + 0.10 * c, by + 0.10 * s)], tinta if i % 2 else oro)
        L([(-0.8, 0.68), (0.8, 0.68)])
    elif que == "humo":
        for k in (-0.34, 0.0, 0.34):
            L([(k + 0.16 * math.sin(i * 0.42 + k * 4) * (0.3 + i / 24), 0.8 - 1.6 * i / 24) for i in range(25)], oro if k == 0 else tinta)
    elif que == "casa":
        P([(-0.75, 0.0), (0, -0.62), (0.75, 0.0)]); L([(-0.56, 0.0), (-0.56, 0.62), (0.56, 0.62), (0.56, 0.0)]); O(0, 0.26, 0.2, oro, g); L([(-0.2, 0.62), (-0.2, 0.26)], oro); L([(0.2, 0.62), (0.2, 0.26)], oro)
    elif que == "arrecife":
        for bx, q in ((-0.42, 0.75), (0.0, 1.05), (0.44, 0.7)):
            L([(bx, 0.6), (bx, 0.6 - q)], tinta, g * 2)
            for s, y0 in ((-1, 0.25), (1, 0.45)):
                L([(bx, 0.6 - q * y0), (bx + s * 0.18, 0.6 - q * y0 - 0.14), (bx + s * 0.18, 0.6 - q * y0 - 0.36)], tinta, g * 2)
        olas(0.76, 1, oro)
    elif que == "olas":
        O(0, -0.32, 0.32, oro, g, oro); olas(0.1, 4)
    elif que == "viento":
        for k, (a, b) in enumerate(((-0.9, 0.5), (-0.6, 0.85), (-0.9, 0.3))):
            y0 = -0.36 + k * 0.36
            L([(a, y0), (b - 0.2, y0)] + [(b - 0.2 + 0.2 * math.sin(t * 0.5), y0 - 0.2 + 0.2 * math.cos(t * 0.5)) for t in range(9)], oro if k == 1 else tinta)
    elif que == "naranja":
        O(0, 0.1, 0.62, oro, g, oro); O(0, 0.1, 0.50, fondo, g)
        for i in range(8):
            L([(0, 0.1), (0.5 * math.cos(i * PI / 4 + 0.2), 0.1 + 0.5 * math.sin(i * PI / 4 + 0.2))], fondo)
        P([(0.05, -0.55), (0.32, -0.88), (0.72, -0.84), (0.44, -0.56)])
    elif que == "cafe":
        for sx, sy, c in ((-0.32, -0.18, tinta), (0.3, 0.2, oro)):
            P([(sx + 0.42 * math.cos(t * PI / 12) * 0.8 - 0.42 * math.sin(t * PI / 12) * 0.55, sy + 0.42 * math.cos(t * PI / 12) * 0.6 + 0.42 * math.sin(t * PI / 12) * 0.75) for t in range(24)], c)
            L([(sx - 0.24, sy - 0.24), (sx - 0.02, sy - 0.04), (sx + 0.0, sy + 0.06), (sx + 0.24, sy + 0.24)], fondo)
    elif que == "vid":
        for i, n in enumerate((4, 3, 2, 1)):
            for k in range(n):
                O((k - (n - 1) / 2) * 0.32, -0.12 + i * 0.27, 0.16, tinta, g, tinta)
        P([(-0.05, -0.3), (-0.5, -0.36), (-0.62, -0.72), (-0.3, -0.62), (-0.1, -0.86), (0.08, -0.6), (0.36, -0.64), (0.2, -0.36)], oro)
    elif que == "burbujas":
        for i, (bx, by, q) in enumerate(((0, 0.62, 0.1), (-0.2, 0.36, 0.13), (0.16, 0.2, 0.16), (-0.12, -0.08, 0.12), (0.26, -0.22, 0.10), (-0.26, -0.42, 0.18), (0.12, -0.6, 0.14))):
            O(bx, by, q, oro if i % 2 else tinta)
    elif que == "faro":
        P([(-0.24, 0.72), (-0.15, -0.34), (0.15, -0.34), (0.24, 0.72)]); P([(-0.215, 0.36), (-0.19, 0.06), (0.19, 0.06), (0.215, 0.36)], oro); d.rectangle([x - 0.12 * r, y - 0.58 * r, x + 0.12 * r, y - 0.38 * r], fill=oro); P([(-0.2, -0.58), (0, -0.82), (0.2, -0.58)])
        for s in (-1, 1):
            L([(s * 0.22, -0.48), (s * 0.95, -0.72)], oro); L([(s * 0.22, -0.46), (s * 0.95, -0.40)], oro)
        olas(0.8, 1)
    elif que == "manglar":
        for s in (-1, 1):
            for k in range(4):
                L([(s * 0.04, 0.05), (s * (0.18 + 0.2 * k), 0.22), (s * (0.24 + 0.22 * k), 0.75)], tinta)
        L([(0, 0.2), (0, -0.3)], tinta, g * 2)
        for bx, by, q in ((-0.34, -0.4, 0.3), (0.34, -0.4, 0.3), (0, -0.58, 0.34)):
            O(bx, by, q, oro, g, oro)
    elif que == "gota":
        P([(0.55 * math.sin(t * PI / 12) * (0.5 - 0.5 * math.cos(t * PI / 12)) ** 0.55, -0.15 - 0.72 * math.cos(t * PI / 12)) for t in range(25)]); L([(-0.2, 0.2), (-0.12, 0.34), (0.02, 0.4)], fondo)
    elif que == "olivo":
        L([(-0.8, 0.5), (-0.1, 0.05), (0.8, -0.5)])
        for i in range(6):
            t = -0.6 + i * 0.26; px, py = t, 0.5 - (t + 0.8) * 0.62
            for s in (-1, 1):
                P([(px, py), (px + 0.10 + 0.05 * s, py + s * 0.17 - 0.06), (px + 0.34, py + s * 0.30 - 0.16), (px + 0.17, py + s * 0.10 - 0.10)], tinta if (i + s) % 3 else oro)
        O(-0.3, 0.52, 0.15, tinta, g, tinta)
    elif que == "chile":
        P([(-0.62, -0.42), (-0.36, -0.56), (-0.1, -0.36), (0.12, 0.0), (0.42, 0.28), (0.86, 0.36), (0.46, 0.5), (0.02, 0.36), (-0.34, 0.06), (-0.58, -0.2)]); L([(-0.5, -0.5), (-0.62, -0.72), (-0.46, -0.86)], oro, g * 2)
    elif que == "hierbas":
        L([(0, 0.75), (0, -0.75)])
        for i in range(5):
            y0 = 0.5 - i * 0.28
            for s in (-1, 1):
                P([(0, y0), (s * 0.26, y0 - 0.26), (s * (0.5 - i * 0.05), y0 - 0.28), (s * 0.26, y0 - 0.08)], tinta if i % 2 else oro)


def _etiqueta(marca, tipo, fondo, tinta, que="volcan", traza="marco", dato="", oro=ORO):
    """Etiqueta de botella. Trazas: «marco» clásica con filete doble; «alta» el dibujo grande y poca letra; «franja» color partido; «sello» medallón al centro."""
    def pinta(d, w, h):
        u, c, m = w / 96, w / 2, marca.upper()
        d.rectangle([0, 0, w, h], fill=fondo)
        pal = m.split(" ")
        if len(pal) > 2:                                          # «Amargo del Puerto»: las palabritas van con la que sigue
            pal = [pal[0], " ".join(pal[1:])]
        if traza == "alta":
            _viñeta(d, que, c, 38 * u, 25 * u, tinta, oro, fondo)
            d.line([c - 9 * u, 72 * u, c + 9 * u, 72 * u], fill=oro, width=round(0.8 * u))
            for i, p in enumerate(pal):
                _letras(d, c, (78 + i * 13) * u, p, "libro", 12 * u, tinta, 0.10, 80 * u)
            _letras(d, c, 108 * u, tipo, "libro_i", 8.5 * u, tinta, 0, 80 * u)
            _letras(d, c, 119 * u, "ISLA LA ENCANTADA", "sans", 4.2 * u, oro, 0.18, 80 * u)
        elif traza == "franja":
            d.rectangle([0, 0, w, 46 * u], fill=tinta); d.rectangle([0, 47.5 * u, w, 48.5 * u], fill=oro)
            _viñeta(d, que, c, 24 * u, 17 * u, fondo, oro, tinta)
            for i, p in enumerate(pal):
                _letras(d, c, (56 + i * 16) * u, p, "libro_b", 14.5 * u, tinta, 0.03, 84 * u)
            _letras(d, c, (58 + len(pal) * 16) * u, tipo, "libro_i", 9 * u, tinta, 0, 82 * u)
            _letras(d, c, 110 * u, dato, "sans", 5 * u, tinta, 0.08, 82 * u)
            _letras(d, c, 119 * u, "ISLA LA ENCANTADA", "sans", 4.2 * u, oro, 0.18, 80 * u)
        elif traza == "sello":
            _marco(d, w, h, u, oro, 3.5, 0.7)
            d.ellipse([c - 25 * u, 9 * u, c + 25 * u, 59 * u], outline=oro, width=round(1.1 * u)); d.ellipse([c - 22.5 * u, 11.5 * u, c + 22.5 * u, 56.5 * u], outline=oro, width=max(1, round(0.4 * u)))
            _viñeta(d, que, c, 34 * u, 15 * u, tinta, oro, fondo)
            for i, p in enumerate(pal):
                _letras(d, c, (64 + i * 14) * u, p, "libro_b", 13 * u, tinta, 0.04, 80 * u)
            _letras(d, c, (67 + len(pal) * 14) * u, tipo, "libro_i", 9 * u, tinta, 0, 78 * u)
            _letras(d, c, 108 * u, dato, "sans", 4.6 * u, tinta, 0.08, 78 * u)
            _letras(d, c, 116 * u, "ISLA LA ENCANTADA", "sans", 4.2 * u, oro, 0.18, 78 * u)
        else:
            _marco(d, w, h, u, oro, 3.5, 1.0, True)
            _viñeta(d, que, c, 25 * u, 14.5 * u, tinta, oro, fondo)
            for i, p in enumerate(pal):
                _letras(d, c, (44 + i * 16) * u, p, "libro_b", 15 * u, tinta, 0.02, 78 * u)
            y = (48 + len(pal) * 16) * u
            d.line([c - 26 * u, y, c - 5 * u, y], fill=oro, width=round(0.8 * u)); d.line([c + 5 * u, y, c + 26 * u, y], fill=oro, width=round(0.8 * u)); d.polygon([(c - 2 * u, y), (c, y - 2 * u), (c + 2 * u, y), (c, y + 2 * u)], fill=oro)
            _letras(d, c, y + 4 * u, tipo, "libro_i", 9.5 * u, tinta, 0, 78 * u)
            _letras(d, c, 106 * u, dato, "sans", 4.8 * u, tinta, 0.08, 78 * u)
            _letras(d, c, 114 * u, "ISLA LA ENCANTADA", "sans", 4.2 * u, oro, 0.18, 78 * u)
    return pinta


ETIQUETAS = {
    "tequila_blanco": ("Sal y Luna", "tequila blanco", "#f3efe4", "#1d2a33", "sol_luna", "alta", ""),
    "tequila_reposado": ("Casa Encantada", "tequila reposado", "#efe2c2", "#3a2412", "agave", "marco", "100 % DE AGAVE AZUL"),
    "tequila_anejo": ("Casa Encantada", "extra añejo", "#17110c", "#d9b77a", "casa", "sello", "LOTE DE LA CASA · BARRICA 7"),
    "mezcal": ("Volcán Dormido", "mezcal espadín", "#e9e2d0", "#27301f", "volcan", "franja", "HORNO DE PIEDRA · LOTE 12"),
    "mezcal_ancestral": ("Humo Viejo", "mezcal tobalá", "#d8c8a4", "#2a2018", "humo", "alta", ""),
    "whisky": ("Cráter Doce", "whisky de malta", "#1c1410", "#d9b77a", "volcan", "marco", "DOCE AÑOS EN ROBLE"),
    "ron": ("Arrecife", "ron añejo", "#f0e6cf", "#5a1c12", "arrecife", "sello", "SOLERA · MELAZA DE CAÑA"),
    "ginebra": ("Laguna Clara", "ginebra botánica", "#e4eee9", "#12404a", "hierbas", "marco", "ENEBRO · LIMÓN · ALBAHACA"),
    "vodka": ("Brisa Norte", "vodka", "#f4f4f2", "#1b2c4a", "viento", "alta", ""),
    "licor_naranja": ("Naranjo Real", "licor de naranja", "#f2dcb0", "#8a3a0c", "naranja", "sello", "CÁSCARA SECADA AL SOL"),
    "licor_cafe": ("Bruma", "licor de café", "#e9d8bb", "#3a2012", "cafe", "alta", ""),
    "vino_tinto": ("Viña del Cráter", "tinto reserva", "#f2ece0", "#4a0f18", "vid", "marco", "SUELO VOLCÁNICO"),
    "vino_blanco": ("Risco Blanco", "blanco seco", "#f4f1e6", "#4a5a2a", "vid", "alta", ""),
    "vino_rosado": ("Coralina", "rosado", "#f6e6e0", "#9a4a48", "arrecife", "alta", ""),
    "espumoso": ("Espuma de Isla", "brut nature", "#16110a", "#d9b77a", "burbujas", "sello", "MÉTODO TRADICIONAL"),
    "cerveza": ("Faro", "cerveza clara", "#f1e3b4", "#16324a", "faro", "franja", "MALTA Y LÚPULO"),
    "cerveza_oscura": ("Manglar", "cerveza oscura", "#2b1c12", "#e8c98a", "manglar", "franja", "MALTA TOSTADA"),
    "amargo": ("Amargo del Puerto", "bíter aromático", "#efe0c0", "#3a1a12", "hierbas", "marco", "GOTAS PARA COCTEL"),
    "agua": ("Manantial", "agua de la isla", "#e8f1f2", "#1d4f5a", "gota", "alta", ""),
    "agua_gas": ("Manantial", "con gas", "#1d4f5a", "#e8f1f2", "burbujas", "alta", ""),
    "aceite": ("Olivar del Risco", "aceite de oliva", "#e9e6c8", "#3a4a1a", "olivo", "marco", "PRIMERA PRENSA EN FRÍO"),
    "salsa": ("Fuego Lento", "salsa habanera", "#f0d8a0", "#8a1a0c", "chile", "franja", "HECHA EN MOLCAJETE"),
}
for _k, _e in ETIQUETAS.items():
    ATLAS.celda("et_" + _k, 96, 128, _etiqueta(*_e))


def _pinta_carta(titulo, renglones, fondo=HUESO, tinta=NOCHE, oro=ORO):
    def pinta(d, w, h):
        u, n = w / 192, sum(1 for r in renglones if r[0] == "#")
        d.rectangle([0, 0, w, h], fill=fondo)
        _marco(d, w, h, u, oro, 7, 1.0)
        _letras(d, w / 2, 17 * u, titulo, "libro_b", 19 * u, tinta, 0.02, 160 * u)
        d.line([w / 2 - 22 * u, 42 * u, w / 2 + 22 * u, 42 * u], fill=oro, width=round(u))
        alto = min(17 * u, (h - 62 * u) / (len(renglones) + 0.35 * n)); y = 48 * u
        for r in renglones:
            if r[0] == "#":
                y += alto * 0.35; _letras(d, w / 2, y + alto * 0.2, r[1:].upper(), "sans_b", alto * 0.5, oro, 0.16, 160 * u)
            else:
                _letras(d, w / 2, y + alto * 0.05, r, "libro", alto * 0.76, tinta, 0, 164 * u)
            y += alto
    return pinta


def _pinta_portada(d, w, h):
    u = w / 192
    d.rectangle([0, 0, w, h], fill=NOCHE)
    _marco(d, w, h, u, ORO, 9, 0.9, True)
    d.ellipse([w / 2 - 30 * u, h * 0.20, w / 2 + 30 * u, h * 0.20 + 60 * u], outline="#d9b77a", width=round(1.2 * u))
    _viñeta(d, "volcan", w / 2, h * 0.20 + 29 * u, 19 * u, "#d9b77a", "#f1e2bd", NOCHE)
    _letras(d, w / 2, h * 0.48, "LA ENCANTADA", "libro", 20 * u, "#e8d5a8", 0.14, 150 * u)
    _letras(d, w / 2, h * 0.58, "restaurante", "libro_i", 15 * u, "#e8d5a8")
    _letras(d, w / 2, h * 0.88, "ISLA LA ENCANTADA", "sans", 6.5 * u, ORO, 0.2)


def _pinta_numero(n):
    def pinta(d, w, h):
        u = w / 64
        d.rectangle([0, 0, w, h], fill=HUESO)
        _marco(d, w, h, u, ORO, 3, 0.9)
        _letras(d, w / 2, 10 * u, "MESA", "sans", 6.5 * u, "#7a6a4a", 0.25)
        _letras(d, w / 2, 20 * u, str(n), "libro", 46 * u, NOCHE, 0, 52 * u)
    return pinta


def _pinta_cuenta(d, w, h):
    """La nota: lo que se pidió y dónde se firma. Sin importes: en la isla la cuenta se firma a la villa."""
    u, gris = w / 96, "#4a4a48"
    d.rectangle([0, 0, w, h], fill="#fbfaf6")
    _viñeta(d, "volcan", w / 2, 15 * u, 8 * u, NOCHE, ORO, "#fbfaf6")
    _letras(d, w / 2, 26 * u, "LA ENCANTADA", "libro_b", 8.5 * u, "#222", 0.10, 82 * u)
    _letras(d, w / 2, 37 * u, "Mesa 12 · 4 personas", "libro_i", 7 * u, gris)
    y = 52 * u
    for n, que in (("2", "Ceviche Acapulco"), ("1", "Mole de pato"), ("1", "Rib eye Prime"), ("1", "Viña del Cráter"), ("2", "Espresso"), ("1", "Hot cakes de elote")):
        _letras(d, 9 * u, y, n, "sans_b", 6 * u, "#333", 0, None, -1); _letras(d, 18 * u, y, que, "sans", 6 * u, "#333", 0, 70 * u, -1); y += 11 * u
    for x in range(10):
        d.line([(9 + x * 8) * u, y + 3 * u, (13 + x * 8) * u, y + 3 * u], fill="#999", width=max(1, round(0.5 * u)))
    _letras(d, w / 2, y + 9 * u, "Con cargo a su villa", "libro_i", 8 * u, "#222", 0, 80 * u)
    for i, t in enumerate(("Villa", "Firma")):
        yy = y + (32 + i * 20) * u
        d.line([28 * u, yy, 87 * u, yy], fill="#777", width=max(1, round(0.5 * u))); _letras(d, 9 * u, yy - 7 * u, t, "sans", 5.5 * u, gris, 0, None, -1)
    _letras(d, w / 2, h - 17 * u, "Gracias por su visita", "libro_i", 8 * u, NOCHE, 0, 80 * u)


def _pinta_posavasos(d, w, h):
    u, c = w / 96, w / 2
    d.rectangle([0, 0, w, h], fill="#efe6d2")
    d.ellipse([3 * u, 3 * u, w - 3 * u, h - 3 * u], fill=NOCHE)
    for q, g in ((8, 0.9), (10.4, 0.4)):
        d.ellipse([q * u, q * u, w - q * u, h - q * u], outline="#d9b77a", width=max(1, round(g * u)))
    _viñeta(d, "volcan", c, 38 * u, 16 * u, "#d9b77a", "#f1e2bd", NOCHE)
    _letras(d, c, 58 * u, "LA ENCANTADA", "libro", 8 * u, "#e8d5a8", 0.12, 62 * u)
    _letras(d, c, 69 * u, "bar", "libro_i", 8 * u, "#d9b77a")


def _pinta_reservado(d, w, h):
    u = w / 128
    d.rectangle([0, 0, w, h], fill=NOCHE)
    _marco(d, w, h, u, ORO, 4, 0.8)
    _letras(d, w / 2, h / 2 - 11 * u, "RESERVADO", "libro", 17 * u, "#e8d5a8", 0.14, 108 * u)


def _pinta_pantalla(d, w, h):
    u = w / 160
    d.rectangle([0, 0, w, h], fill="#0e1b23"); d.rectangle([0, 0, w, 15 * u], fill="#16323c")
    _letras(d, 6 * u, 3.5 * u, "Mesa 12", "sans_b", 7 * u, "#fff", 0, None, -1); _letras(d, w - 6 * u, 4 * u, "4 personas", "sans", 6 * u, "#a9c4c8", 0, None, 1)
    for i, t in enumerate(("Entradas", "Del mar", "Parrilla", "Postres", "Vinos", "Coctel", "Café", "Agua", "Pan", "Nota", "Dividir", "Enviar")):
        x, y = (6 + (i % 4) * 38) * u, (21 + (i // 4) * 32) * u
        d.rounded_rectangle([x, y, x + 34 * u, y + 28 * u], 4 * u, fill="#c9a35c" if i == 11 else ("#24505a", "#1d3f49", "#2f4650")[i // 4])
        _letras(d, x + 17 * u, y + 10 * u, t, "sans", 6 * u, "#0e1b23" if i == 11 else "#eaf2f2", 0, 31 * u)


def _pinta_pizarra(d, w, h):
    u = w / 192
    d.rectangle([0, 0, w, h], fill="#1c1f1e")
    for i in range(46):                                           # gis mal borrado
        x, y = (i * 71 % 180 + 4) * u, (i * 113 % 240 + 6) * u
        d.line([x, y, x + (14 + i % 5 * 7) * u, y - (3 + i % 3 * 3) * u], fill=("#212524", "#242827", "#1f2322")[i % 3], width=round((3 + i % 4) * u))
    _letras(d, w / 2, 12 * u, "Hoy", "libro_i", 32 * u, "#f1ead8")
    d.line([w / 2 - 34 * u, 54 * u, w / 2 + 34 * u, 52.5 * u], fill="#c9c2b0", width=round(1.2 * u))
    for i, (r, c) in enumerate((("Margarita de la casa", "#f1ead8"), ("Mezcal con naranja", "#e8c98a"), ("Paloma de toronja", "#f1ead8"), ("Carajillo", "#e8c98a"), ("Cerveza Faro bien fría", "#f1ead8"), ("Agua de jamaica", "#e59a8a"))):
        _letras(d, w / 2, (64 + i * 30) * u, r, "libro_i", 18 * u, c, 0, 168 * u)


def _pinta_comanda(d, w, h):
    u = w / 96
    d.rectangle([0, 0, w, h], fill="#fdf6c8")
    _letras(d, 8 * u, 7 * u, "Mesa 12", "sans_b", 10 * u, "#1d2a33", 0, None, -1); _letras(d, w - 8 * u, 9 * u, "20:40", "sans", 7 * u, "#555", 0, None, 1)
    d.line([8 * u, 23 * u, w - 8 * u, 23 * u], fill="#888", width=max(1, round(0.7 * u)))
    for i, r in enumerate(("2  ceviche", "1  mole de pato", "1  rib eye 3/4", "1  burger s/cebolla", "1  risotto")):
        _letras(d, 8 * u, (30 + i * 18) * u, r, "libro_i", 11 * u, "#16264a", 0, 80 * u, -1)
        if i < 2:
            d.line([8 * u, (37 + i * 18) * u, 74 * u, (36 + i * 18) * u], fill="#a8341f", width=max(1, round(0.9 * u)))


ATLAS.celda("carta_portada", 192, 288, _pinta_portada)
ATLAS.celda("carta_dentro", 192, 288, _pinta_carta("La carta", ["#Cocina mexicana", "Taco de camarón al pastor", "Tostadas de atún estilo Baja", "Mole poblano con pato", "Chiles en nogada", "#Del mar", "Ceviche de corvina", "Pulpo al olivo", "Sushi omakase de la isla", "#De la parrilla", "Rib eye Prime", "Burger de wagyu con trufa", "#Postres", "Hot cakes de elote"]))
ATLAS.celda("carta_vinos", 192, 288, _pinta_carta("Vinos y destilados", ["#Tintos", "Viña del Cráter reserva", "#Blancos y rosados", "Risco Blanco", "Coralina", "#Espumosos", "Espuma de Isla brut", "#Agaves", "Casa Encantada reposado", "Sal y Luna blanco", "Volcán Dormido espadín", "Humo Viejo tobalá", "#Del mundo", "Cráter Doce · Arrecife"], fondo="#1b2d33", tinta="#efe6d2"))
ATLAS.celda("pizarra", 192, 256, _pinta_pizarra)
for _n in (3, 7, 12, 18, 21, 24):
    ATLAS.celda(f"numero_{_n}", 64, 80, _pinta_numero(_n))
ATLAS.celda("cuenta", 96, 224, _pinta_cuenta)
ATLAS.celda("posavasos", 96, 96, _pinta_posavasos)
ATLAS.celda("reservado", 128, 64, _pinta_reservado)
ATLAS.celda("pantalla_pos", 160, 120, _pinta_pantalla)
ATLAS.celda("comanda", 96, 128, _pinta_comanda)


# ── Cubertería ──────────────────────────────────────────────────────────────────────────────────────────
# Forjada de una pieza: mango en lágrima con peso atrás, cuello grueso que arquea, y la cabeza que baja a tocar la mesa.
ACERO = "acero_pulido"


def _mango(y0, y1, a=0.0088, a1=0.0027, z1=0.0125, g=0.0030):
    """Estaciones (y, z, medio ancho, espesor) del mango de un cubierto, de la punta trasera (y0) al cuello (y1)."""
    L = y1 - y0
    return [(y0, 0.0021, a * 0.30, g * 0.55), (y0 + 0.0022, 0.0019, a * 0.74, g * 0.9), (y0 + 0.010, 0.0017, a, g),
            (y0 + L * 0.48, 0.0017 + (z1 - 0.0017) * 0.30, a * 0.60, g * 1.05), (y1, z1, a1, g * 1.3)]


def _mango_fino(y0, y1, a=0.0088, a1=0.0027, z1=0.0125, g=0.0030, k=8, sigue=(), ys=()):
    """El mismo mango, de cerca: la punta cierra en redondo y el lomo corre sin quiebres hasta el cuello. `sigue` = estaciones de lo que viene después del cuello
    (para que todo sea UNA curva) y `ys` dónde leerlas. Devuelve (anillos del mango, estaciones leídas después del cuello)."""
    L = y1 - y0
    a *= min(1.0, L / 0.115) ** 0.6                            # en los chicos (café, espresso, ostras) el remate también es chico
    punta = [(y0 + 0.0105 * (1 - math.cos(q)), 0.0021 - 0.0004 * math.sin(q), a * math.sin(q), g * (0.50 + 0.50 * math.sin(q))) for q in (math.radians(v) for v in (12, 32, 54, 74))]
    E = [(y0 + 0.0105, 0.0017, a, g, 0.0), (y0 + L * 0.32, 0.0017 + (z1 - 0.0017) * 0.13, a * 0.78, g, 0.0), (y0 + L * 0.58, 0.0017 + (z1 - 0.0017) * 0.49, a * 0.51, g * 1.06, 0.0),
         (y0 + L * 0.82, 0.0017 + (z1 - 0.0017) * 0.89, a1 * 1.10, g * 1.2, 0.0), (y1, z1, a1, g * 1.25, 0.0)] + [tuple(e) + (0.0,) * (5 - len(e)) for e in sigue]
    punta = punta if sobrio() == 1 else [punta[k] for k in (0, 1, 3)]
    cuerpo = por_curva(E, [y0 + 0.0105 + (L - 0.0105) * t for t in ((0, 0.11, 0.24, 0.37, 0.50, 0.62, 0.74, 0.86, 1.0) if sobrio() == 1 else (0, 0.24, 0.50, 0.74, 1.0))])
    return [ovalo(*e, k=k) for e in punta + cuerpo], por_curva(E, ys)


CERRO = [[(-1.0, -0.42), (-0.36, 0.66), (-0.06, 0.14), (0.30, 0.50), (1.0, -0.42)], [(-1.0, -0.86), (-0.33, -0.68), (0.33, -0.86), (1.0, -0.68)]]


def _sello(o, cuerpo, y, e=0.0040, mat=ACERO, g=0.00042):
    """El cerro y su ola grabados a buril en el mango: cada raya es una canalita en V sobre el lomo, y por eso brilla al revés que el metal que la rodea."""
    A = [np.asarray(p) for p, _ in cuerpo]
    ys = [float(p[:, 1].mean()) for p in A]

    def lomo(p, x):                                            # la altura de arriba del anillo en x
        q = p[p[:, 2] >= p[:, 2].mean() - 1e-9]; q = q[np.argsort(q[:, 0])]
        return float(np.interp(x, q[:, 0], q[:, 2]))

    def en(x, v):
        i = min(max(int(np.searchsorted(ys, v)) - 1, 0), len(A) - 2)
        t = (v - ys[i]) / (ys[i + 1] - ys[i])
        return np.array([x, v, lomo(A[i], x) * (1 - t) + lomo(A[i + 1], x) * t + 0.00005])
    P, N, T = [], [], []
    for raya in CERRO:
        for (a, b), (c, d) in zip(raya[:-1], raya[1:]):
            p, q = np.array([a * e, y + b * e]), np.array([c * e, y + d * e])
            l = (q - p) / np.linalg.norm(q - p); n = np.array([-l[1], l[0]])
            for s in (1, -1):
                k = len(P)
                P += [en(*p), en(*q), en(*(q + n * g * s)), en(*(p + n * g * s))]
                N += [np.array([-n[0] * s * 0.62, -n[1] * s * 0.62, 0.78])] * 4
                T += [(k, k + 1, k + 2), (k, k + 2, k + 3)] if s > 0 else [(k, k + 2, k + 1), (k, k + 3, k + 2)]
    P, N = np.array(P), np.array(N)
    o._crudo(mat, P, N, lib._uv_caja(P, N), np.ones((len(P), 3)), np.array(T))


def _cabeza_tenedor(o, y0, z1, yc, yr, y1, w, dientes, zc, dz, mat):
    """La cabeza del tenedor en una sola cáscara con su mango: palma honda, ranuras de fondo redondo y dientes que se afinan y levantan."""
    L, am = yr - yc, 0.0027
    mango, filas = _mango_fino(y0, yc, z1=z1, sigue=[(yc + L * 0.34, z1 - (z1 - zc) * 0.42, am + (w - am) * 0.26, 0.0030, 0.0004), (yc + L * 0.66, zc + (z1 - zc) * 0.12, am + (w - am) * 0.80, 0.0023, 0.0013), (yc + L * 0.86, zc + (z1 - zc) * 0.025, w * 0.970, 0.0020, 0.0016), (yr, zc, w, 0.0019, 0.0017)],
                               ys=[yc + L * t for t in ((0.15, 0.30, 0.46, 0.62, 0.77, 0.90) if sobrio() == 1 else (0.15, 0.38, 0.62, 0.88))])
    _sello(o, mango, y0 + 0.0155 * min(1.0, (yc - y0) / 0.115) ** 0.6, 0.0040 * min(1.0, (yc - y0) / 0.115) ** 0.6, mat)
    P, T, ini = [], [], []
    for p, _ in mango:                                         # el mango, anillo por anillo
        ini.append(len(P)); P += [tuple(q) for q in p]
    n = len(mango[0][0])
    for a, b in zip(ini[:-1], ini[1:]):
        T += [t for k in range(n) for t in ((a + k, a + (k + 1) % n, b + (k + 1) % n), (a + k, b + (k + 1) % n, b + k))]
    c = len(P); P.append(tuple(np.mean(mango[0][0], axis=0)))
    T += [(c, ini[0] + (k + 1) % n, ini[0] + k) for k in range(n)]

    def hilera(xs, ys, z, t, onda):                            # una fila de la palma por arriba y por abajo; xs de +w a −w
        ii = []
        for s in (1, -1):
            ii.append(list(range(len(P), len(P) + len(xs))))
            for x, y in zip(xs, ys):
                P.append((x, y, z - onda * (1 - (x / w) ** 2) + s * t / 2))
        return ii
    q = 7
    hs = [hilera([wd * math.cos(PI * k / (q - 1)) for k in range(q)], [y] * q, z, t, onda) for y, z, wd, t, onda in filas]
    u = [k / (q - 1) for k in range(q)]
    paso, ran = 2 * w / dientes, min(0.0014, 2 * w / dientes * 0.21)                    # medio ancho de la ranura
    xs, ys, lado = [], [], []                                  # la orilla donde nacen los dientes: borde, U, borde, U…
    for i in range(dientes):
        xd = w - paso * i
        a, b = xd - (0 if i == 0 else ran), xd - paso + (0 if i == dientes - 1 else ran)
        lado.append(len(xs)); xs += [a, b]; ys += [yr + ran, yr + ran]
        if i < dientes - 1:
            for g in (45, 90, 135):
                xs.append(xd - paso + ran * math.cos(math.radians(g))); ys.append(yr + ran - ran * math.sin(math.radians(g)) * 1.15)
    raiz = hilera(xs, ys, zc, 0.0019, 0.0017)
    # mango → primera fila: el óvalo se abre (la mitad de arriba con la cara de arriba, la de abajo con la de abajo)
    m = ini[-1]; med = n // 2
    T += _cremallera([m + k for k in range(med + 1)], [k / med for k in range(med + 1)], hs[0][0], u)
    T += [t[::-1] for t in _cremallera([m + (n - k) % n for k in range(med + 1)], [k / med for k in range(med + 1)], hs[0][1], u)]
    T += [(m, hs[0][1][0], hs[0][0][0])[::-1], (m + med, hs[0][1][-1], hs[0][0][-1])]
    ur = [(w - x) / (2 * w) for x in xs]
    for A, B, ua, ub in [(a, b, u, u) for a, b in zip(hs[:-1], hs[1:])] + [(hs[-1], raiz, u, ur)]:
        T += _cremallera(A[0], ua, B[0], ub) + [t[::-1] for t in _cremallera(A[1], ua, B[1], ub)]
        for k, v in ((0, True), (-1, False)):                  # los cantos de la palma
            a, b, c2, d = A[0][k], B[0][k], B[1][k], A[1][k]
            T += [(a, b, c2), (a, c2, d)] if v else [(a, c2, b), (a, d, c2)]
    for i in range(dientes - 1):                               # el fondo redondo de cada ranura
        for k in range(lado[i] + 1, lado[i + 1]):
            a, b = k, k + 1
            T += [(raiz[0][a], raiz[1][b], raiz[0][b])[::-1], (raiz[0][a], raiz[1][a], raiz[1][b])[::-1]]
    ld = y1 - yr - ran
    for i in range(dientes):
        a, b = lado[i], lado[i] + 1
        cx = (xs[a] + xs[b]) / 2; md = abs(xs[a] - xs[b]) / 2; punta = cx * 0.965
        ant = [raiz[0][a], raiz[0][b], raiz[1][b], raiz[1][a]]
        for t, r, dzz, g in ((0.18, 0.90, 0.02, 0.0019), (0.42, 0.80, 0.10, 0.0020), (0.64, 0.70, 0.30, 0.0018), (0.84, 0.56, 0.62, 0.0014), (0.955, 0.36, 0.89, 0.0009), (1.0, 0.13, 1.0, 0.0005))[::1 if sobrio() == 1 else -2][::1 if sobrio() == 1 else -1]:
            x, y, z = cx + (punta - cx) * t, yr + ran + ld * t, zc + dz * dzz
            nue = list(range(len(P), len(P) + 4))
            za, zb = (z - 0.0017 * (1 - min(1.0, ((x + q_ * md * r) / w) ** 2)) for q_ in (1, -1))         # cada orilla sigue la palma honda
            P += [(x + md * r, y, za + g / 2), (x - md * r, y, zb + g / 2), (x - md * r, y, zb - g / 2), (x + md * r, y, za - g / 2)]
            T += [f for k in range(4) for f in ((ant[k], ant[(k + 1) % 4], nue[(k + 1) % 4]), (ant[k], nue[(k + 1) % 4], nue[k]))]
            ant = nue
        T += [(ant[0], ant[1], ant[2]), (ant[0], ant[2], ant[3])]
    o.malla(P, T, mat, None, 48, cerrada=True)


def _tenedor(o, L, ancho, dientes=4, ld=0.05, mat=ACERO, z1=0.0125):
    y0, y1 = -L / 2, L / 2
    yr, w = y1 - ld, ancho / 2                                # raíz de los dientes
    if o.fino:
        yc = yr - 0.036
        return _cabeza_tenedor(o, y0, z1, yc, yr, y1, w, dientes, 0.0029, 0.0078, mat)
    forja(o, _mango(y0, yr - 0.040, z1=z1) + [(yr - 0.026, 0.0108, w * 0.38, 0.0031, 0.0002), (yr - 0.015, 0.0072, w * 0.86, 0.0025, 0.0006), (yr + 0.001, 0.0034, w, 0.0019, 0.0010)], mat, n=2)
    paso = 2 * w / dientes
    wd = paso * 0.33
    for i in range(dientes):
        cx = -w + paso * (i + 0.5)
        zc = 0.0034 - 0.0010 * (1 - (cx / w) ** 2)
        borde = 0.0006 * (cx / w)                             # los de afuera cierran apenas hacia el centro
        o.barrido([(yr - 0.002, zc, wd * 1.1, 0, 0, cx), (yr + ld * 0.5, zc - 0.0002, wd, 0, 0, cx), (y1, zc + 0.0068, wd * 0.4, 0, 0, cx - borde)], mat, k=1)


def _pala_cuchara(o, yc, lc, ancho, hondo, zb, mat, redonda=False, g=0.0013):
    """El cuenco de la cuchara: óvalo con más panza hacia el mango, orilla con canto y dorso redondo."""
    na, vs = (34 if sobrio() == 1 else 24, (1.0, 0.93, 0.74, 0.42, 0.0)) if o.fino else (13, (1.0, 0.62, 0.0))
    huevo = 0.0 if redonda else 0.13
    ym, P, T = yc + lc / 2, [], []

    def aro(v, cara):
        for i in range(na):
            a = 2 * PI * i / na
            x, y = ancho / 2 * math.sin(a) * (1 - huevo * math.cos(a)), lc / 2 * math.cos(a)
            z = zb - hondo * (1 - v ** 2.3) + 0.0012 * (y / lc * 2) ** 2 * v
            q = v if cara or v < 0.99 else v - 0.012
            P.append((x * q, ym + y * q, z if cara else z - g * (1.0 if v < 0.99 else 0.55)))
    vd = ((1.0, 0.72, 0.36) if sobrio() == 1 else (1.0, 0.55)) if o.fino else (1.0,)               # el dorso, con menos aros: nadie lo ve de cerca
    for v in vs[:-1]:
        aro(v, True)
    q = len(P)                                                # aquí empieza la cara de abajo
    for v in vd:
        aro(v, False)
    ct = len(P); P.append((0, ym, zb - hondo)); cb = len(P); P.append((0, ym, zb - hondo - g))
    nt, nd = len(vs) - 1, len(vd)
    for i in range(na):
        j = (i + 1) % na
        for r in range(nt - 1):
            a, b, c, d = r * na + i, r * na + j, (r + 1) * na + j, (r + 1) * na + i
            T += [(a, b, c), (a, c, d)]
        for r in range(nd - 1):
            a, b, c, d = q + r * na + i, q + r * na + j, q + (r + 1) * na + j, q + (r + 1) * na + i
            T += [(a, c, b), (a, d, c)]
        T += [((nt - 1) * na + i, (nt - 1) * na + j, ct), (q + (nd - 1) * na + j, q + (nd - 1) * na + i, cb), (i, q + i, q + j), (i, q + j, j)]
    o.malla(P, T, mat, None, 62, cerrada=True)


def _cuchara(o, L, ancho, lc, hondo=0.0065, mat=ACERO, redonda=False):
    y0, y1 = -L / 2, L / 2
    yc = y1 - lc                                              # donde empieza el cuenco
    zb = hondo + 0.0016
    if o.fino:                                                 # el mango muere en la orilla del cuenco y sigue por debajo, como lengüeta: por arriba no se encaja
        orilla, k = zb + 0.0012, ancho / 0.043
        z1 = zb + 0.0052
        mango, cola = _mango_fino(y0, yc - 0.020, z1=z1, sigue=[(yc - 0.009, orilla + 0.0018, 0.0027, 0.0033), (yc - 0.001, orilla - 0.0009, 0.0037 * k ** 0.5, 0.0021)], ys=[yc - 0.0165, yc - 0.013, yc - 0.009, yc - 0.0045, yc - 0.001])
        cola += [(yc + lc * 0.06, zb - hondo * (0.72 if redonda else 0.64) - 0.0006, 0.0034 * k, 0.0014), (yc + lc * 0.20, zb - hondo * 0.93 - 0.0011, 0.0020 * k, 0.0010)]
        anillos(o, mango + [ovalo(*e, k=8) for e in cola], mat, None, 60)
        q = min(1.0, (yc - 0.020 - y0) / 0.115) ** 0.6
        _sello(o, mango, y0 + 0.0155 * q, 0.0040 * q, mat)
        _pala_cuchara(o, yc, lc, ancho, hondo, zb, mat, redonda)
        return
    forja(o, _mango(y0, yc - 0.020, z1=zb + 0.0052) + [(yc - 0.004, zb + 0.0022, 0.0027, 0.0032), (yc + 0.006, zb - hondo * 0.42, 0.0042, 0.0018), (yc + lc * 0.24, zb - hondo * 0.80, 0.0016, 0.0010)], mat, n=3)
    _pala_cuchara(o, yc, lc, ancho, hondo, zb, mat, redonda)


def _hoja_filo(o, est, z, mat, bisel=0.0016, suaviza=True):
    """Hoja con lomo, caras planas y bisel. `est` = [(y, x del lomo, x del filo, grueso)…]: el lomo a +X y el filo a −X."""
    E = np.array(est, dtype=float)
    if o.fino and suaviza:
        y = np.concatenate([np.linspace(a, b, 4, endpoint=False) for a, b in zip(E[:-1, 0], E[1:, 0])] + [[E[-1, 0]]])
        E = np.column_stack([y] + [entre(E[:, 0], E[:, c], y) for c in (1, 2, 3)])
    P, T, m = [], [], 5
    for y, xs, xe, t in E:
        b = min(bisel, abs(xs - xe) * 0.45)
        P += [(xs, y, z + t / 2), (xe + b, y, z + t * 0.36), (xe, y, z), (xe + b, y, z - t * 0.36), (xs, y, z - t / 2)]
    for e in range(len(E) - 1):
        for s in range(m):
            a, b, c, d = e * m + s, e * m + (s + 1) % m, (e + 1) * m + (s + 1) % m, (e + 1) * m + s
            T += [(a, b, c), (a, c, d)]
    for e in (0, len(E) - 1):
        T += [(e * m, e * m + 1, e * m + 2), (e * m, e * m + 2, e * m + 3), (e * m, e * m + 3, e * m + 4)]
    o.malla(P, T, mat, None, 14, cerrada=True)


def _cuchillo(o, L, ancho, mango_frac=0.42, punta="redonda", mat=ACERO, mango_mat=None, mango_color=None, sierra=False):
    y0, y1 = -L / 2, L / 2
    ym, w, z = y0 + L * mango_frac, ancho / 2, 0.0040          # fin del mango
    a, lh = 0.0086, y1 - ym
    if not o.fino:
        mango = [(y0, z, a * 0.42, 0.0044), (y0 + 0.003, z, a * 0.86, 0.0068), (y0 + 0.012, z, a, 0.0076), (y0 + (ym - y0) * 0.55, z, a * 0.84, 0.0070), (ym - 0.010, z, a * 0.66, 0.0060)]
        cuello = [(ym - 0.004, z, a * 0.74, 0.0058, 0, w * 0.05), (ym + 0.004, z, a * 0.70, 0.0022, 0, w * 0.12)]
        if mango_mat:                                          # cacha de madera con su virola
            with retoca(o, mango_mat, veta=True):
                forja(o, mango, mango_mat, mango_color, n=3)
            forja(o, [(ym - 0.014, z, a * 0.72, 0.0064), (ym - 0.010, z, a * 0.74, 0.0066)] + cuello, mat, n=2)
        else:
            forja(o, mango + cuello, mat, n=3)
    ym += 0.001
    if punta == "redonda":
        hoja = [(ym, w * 0.72, -w * 0.52, 0.0024), (ym + lh * 0.10, w * 0.80, -w * 0.92, 0.0021), (ym + lh * 0.45, w * 0.86, -w * 1.0, 0.0018), (ym + lh * 0.78, w * 0.92, -w * 0.90, 0.0014),
                (ym + lh * 0.93, w * 0.96, -w * 0.40, 0.0011), (y1 - 0.0015, w * 0.86, w * 0.18, 0.0009), (y1, w * 0.62, w * 0.44, 0.0007)]
    elif punta == "aguda":
        hoja = [(ym, w * 0.70, -w * 0.46, 0.0026), (ym + lh * 0.10, w * 0.78, -w * 0.94, 0.0023), (ym + lh * 0.50, w * 0.86, -w * 1.0, 0.0019), (ym + lh * 0.78, w * 0.86, -w * 0.58, 0.0014), (ym + lh * 0.93, w * 0.70, w * 0.04, 0.0010), (y1, w * 0.46, w * 0.40, 0.0005)]
    else:                                                      # pala (pescado, mantequilla)
        hoja = [(ym, w * 0.50, -w * 0.42, 0.0022), (ym + lh * 0.16, w * 0.62, -w * 0.96, 0.0018), (ym + lh * 0.50, w * 0.92, -w * 1.06, 0.0015), (ym + lh * 0.80, w * 1.0, -w * 0.72, 0.0012), (ym + lh * 0.95, w * 0.92, w * 0.08, 0.0010), (y1, w * 0.74, w * 0.54, 0.0007)]
    if not o.fino:
        _hoja_filo(o, [h for i, h in enumerate(hoja) if i not in (1, len(hoja) - 2)], z, mat)
        return
    # de cerca es una sola pieza forjada: mango ovalado y pesado, virola que se adelgaza y hoja de sección convexa con su bisel
    hoja = _punta(hoja, ym, y1, w, punta)
    q = (0.10, 0.34, 0.62, 0.88)
    fin = ym - 0.012
    mango = [(y0 + 0.0085 * (1 - math.cos(g)), z, a * math.sin(g), 0.0076 * (0.42 + 0.58 * math.sin(g))) for g in (math.radians(v) for v in (14, 34, 58, 90))]
    mango += por_curva([(y0 + 0.0085, z, a, 0.0076), (y0 + (fin - y0) * 0.55, z, a * 0.86, 0.0070), (fin, z, a * 0.70, 0.0060)], [y0 + 0.0085 + (fin - y0 - 0.0085) * t for t in (0.28, 0.55, 0.80, 1.0)])
    r = a * 0.70
    virola = [(fin - 0.0004, z, r * 1.02, 0.0062), (fin + 0.0001, z, r * 1.08, 0.0068), (fin + 0.0026, z, r * 1.08, 0.0068), (fin + 0.0031, z, r * 1.02, 0.0062)]
    cuello = por_curva([(fin + 0.0031, z, r * 1.02, 0.0062, 0, 0), (fin + 0.0065, z, r * 0.96, 0.0050, 0, w * 0.02), (fin + 0.0110, z, r * 0.93, 0.0030, 0, w * 0.06), (fin + 0.0122, z, r * 0.95, 0.0025, 0, w * 0.08)], [fin + 0.0031 + 0.0091 * t for t in (0, 0.25, 0.5, 0.75, 1.0)])
    cuerpo = [ovalo(*e) for e in mango]
    H = [_seccion_hoja(e, z) for e in hoja]
    if mango_mat:                                              # cachas de madera, remachadas, contra la virola de acero
        with retoca(o, mango_mat, veta=True):
            anillos(o, cuerpo, mango_mat, mango_color, 60)
        for y in (y0 + 0.024, y0 + (fin - y0) * 0.52, y0 + (fin - y0) * 0.86):
            with o.en(0, y, z + float(entre([e[0] for e in mango], [e[3] for e in mango], y)) / 2 - 0.0002):
                o.revolucion([(0.0021, 0), (0.0019, 0.00045), (0, 0.0006)], mat, lados(o, 6, 12))
    else:
        anillos(o, cuerpo, mat, None, 60)
        _sello(o, cuerpo, y0 + 0.0165, 0.0036, mat)
    anillos(o, [ovalo(*e, k=14) for e in virola], mat, None, 35)
    anillos(o, [ovalo(*e, k=12) for e in cuello], mat, None, 60)
    anillos(o, H, mat, None, 24)
    if sierra:                                                 # la sierra fina del último tramo: ondas talladas en el filo
        E = np.array(hoja)
        P, T, n = [], [], 40
        for i, y in enumerate(np.linspace(ym + lh * 0.42, ym + lh * 0.84, n)):
            x = float(entre(E[:, 0], E[:, 2], y))
            P += [(x + 0.0019, y, z + 0.00072), (x + (0.0002 if i % 2 else -0.0004), y, z), (x + 0.0019, y, z - 0.00072)]
            if i:
                j = 3 * i
                T += [(j - 3, j, j + 1), (j - 3, j + 1, j - 2), (j - 2, j + 1, j + 2), (j - 2, j + 2, j - 1)]
        o.malla(P, [t[::-1] for t in T], mat, None, 20)


def _seccion_hoja(e, z, bisel=0.0019):
    """Corte de la hoja: lomo a +X con su canto, cara apenas abombada, bisel y filo a −X. Siete puntos, en el orden de `ovalo`."""
    y, xs, xe, t = e
    an = abs(xs - xe); b = min(bisel, an * 0.42)
    m = xs - (an - b) * 0.45
    return np.array([(xs, y, z + t * 0.36), (m, y, z + t * 0.50), (xe + b, y, z + t * 0.36), (xe, y, z), (xe + b, y, z - t * 0.36), (m, y, z - t * 0.50), (xs, y, z - t * 0.36)]), (0.02, 0.25, 0.42, 0.5, 0.58, 0.75, 0.98)


def _punta(hoja, ym, y1, w, cual):
    """La silueta de la hoja leída por una curva, con la punta cerrada en redondo (o en pico, la de carne) sin escalones."""
    lh = y1 - ym
    if cual == "aguda":
        c = [(ym, w * 0.62, -w * 0.40, 0.0026), (ym + lh * 0.06, w * 0.70, -w * 0.84, 0.0024), (ym + lh * 0.14, w * 0.78, -w * 0.97, 0.0022), (ym + lh * 0.45, w * 0.86, -w * 1.0, 0.0019), (ym + lh * 0.72, w * 0.84, -w * 0.70, 0.0015), (ym + lh * 0.90, w * 0.70, -w * 0.06, 0.0010), (y1, w * 0.46, w * 0.42, 0.0004)]
        return por_curva(c, [ym + lh * t for t in (0, 0.03, 0.07, 0.14, 0.30, 0.46, 0.60, 0.72, 0.82, 0.91, 0.97, 1.0)])
    if cual == "redonda":
        base, yp, xc = [(ym, w * 0.62, -w * 0.40, 0.0025), (ym + lh * 0.07, w * 0.74, -w * 0.84, 0.0022), (ym + lh * 0.18, w * 0.80, -w * 0.96, 0.0020), (ym + lh * 0.48, w * 0.88, -w * 1.0, 0.0017), (ym + lh * 0.82, w * 0.92, -w * 0.92, 0.0013)], ym + lh * 0.82, w * 0.30
        s, f = w * 0.92, -w * 0.92
    else:                                                      # pala: panza ancha y punta que vuelve al lomo
        base, yp, xc = [(ym, w * 0.46, -w * 0.36, 0.0023), (ym + lh * 0.08, w * 0.52, -w * 0.74, 0.0020), (ym + lh * 0.22, w * 0.66, -w * 1.0, 0.0018), (ym + lh * 0.50, w * 0.92, -w * 1.06, 0.0015), (ym + lh * 0.70, w * 1.0, -w * 0.88, 0.0013)], ym + lh * 0.70, w * 0.60
        s, f = w * 1.0, -w * 0.88
    arco = [(yp + (y1 - yp) * math.sin(q), xc + (s - xc) * math.cos(q) ** (0.45 if cual == "redonda" else 0.55), xc + (f - xc) * math.cos(q) ** (0.9 if cual == "redonda" else 1.15), 0.0013 - 0.0007 * q / (PI / 2)) for q in (math.radians(g) for g in (20, 38, 54, 68, 79, 87))]
    return por_curva(base, [ym + (yp - ym) * t for t in (0, 0.05, 0.11, 0.22, 0.42, 0.64, 0.84, 1.0)]) + arco


@objeto("tenedor_mesa", "Tenedor de mesa", "cubertería", medidas=(0.025, 0.205, 0.0145), donde="a la izquierda del plato", max_tris=110, v=2)
def tenedor_mesa(o):
    _tenedor(o, 0.205, 0.025)


@objeto("tenedor_ensalada", "Tenedor de ensalada", "cubertería", medidas=(0.023, 0.18, 0.0145), donde="a la izquierda, por fuera del tenedor de mesa", max_tris=110, v=2)
def tenedor_ensalada(o):
    _tenedor(o, 0.18, 0.023, ld=0.042)


@objeto("tenedor_pescado", "Tenedor de pescado", "cubertería", medidas=(0.027, 0.185, 0.0145), donde="a la izquierda cuando hay pescado", max_tris=100, v=2)
def tenedor_pescado(o):
    _tenedor(o, 0.185, 0.027, dientes=3, ld=0.04)


@objeto("tenedor_postre", "Tenedor de postre", "cubertería", medidas=(0.02, 0.155, 0.0125), donde="arriba del plato, mango a la izquierda", max_tris=90, v=2)
def tenedor_postre(o):
    _tenedor(o, 0.155, 0.02, dientes=3, ld=0.036, z1=0.0105)


@objeto("tenedor_ostras", "Tenedor de ostras", "cubertería", medidas=(0.0175, 0.14, 0.012), donde="sobre el plato de mariscos", max_tris=90, v=2)
def tenedor_ostras(o):
    _tenedor(o, 0.14, 0.013, dientes=3, ld=0.03, z1=0.0100)


@objeto("cuchillo_mesa", "Cuchillo de mesa", "cubertería", medidas=(0.02, 0.24, 0.0078), donde="a la derecha del plato, filo hacia el plato", max_tris=100, v=2)
def cuchillo_mesa(o):
    _cuchillo(o, 0.24, 0.02, sierra=True)


@objeto("cuchillo_carne", "Cuchillo de carne con mango de madera", "cubertería", medidas=(0.021, 0.235, 0.0078), donde="a la derecha cuando hay corte", max_tris=110, v=2)
def cuchillo_carne(o):
    _cuchillo(o, 0.235, 0.021, punta="aguda", mango_mat="madera_obj", mango_color="ebano")


@objeto("cuchillo_pescado", "Pala de pescado", "cubertería", medidas=(0.0245, 0.205, 0.0078), donde="a la derecha cuando hay pescado", max_tris=90, v=2)
def cuchillo_pescado(o):
    _cuchillo(o, 0.205, 0.024, punta="pala")


@objeto("cuchillo_mantequilla", "Cuchillo de mantequilla", "cubertería", medidas=(0.0175, 0.165, 0.0078), donde="atravesado sobre el plato de pan", max_tris=90, v=2)
def cuchillo_mantequilla(o):
    _cuchillo(o, 0.165, 0.017, mango_frac=0.5, punta="pala")


@objeto("cuchara_sopa", "Cuchara sopera", "cubertería", medidas=(0.043, 0.195, 0.0155), donde="a la derecha del cuchillo", max_tris=170, v=2)
def cuchara_sopa(o):
    _cuchara(o, 0.195, 0.043, 0.066)


@objeto("cuchara_postre", "Cuchara de postre", "cubertería", medidas=(0.036, 0.175, 0.0145), donde="arriba del plato, mango a la derecha", max_tris=170, v=2)
def cuchara_postre(o):
    _cuchara(o, 0.175, 0.036, 0.056, hondo=0.0055)


@objeto("cuchara_consome", "Cuchara de consomé", "cubertería", medidas=(0.042, 0.17, 0.0155), donde="con la taza de consomé", max_tris=170, v=2)
def cuchara_consome(o):
    _cuchara(o, 0.17, 0.042, 0.044, redonda=True)


@objeto("cucharita_cafe", "Cucharita de café", "cubertería", medidas=(0.029, 0.135, 0.0135), donde="en el plato de la taza", max_tris=160, v=2)
def cucharita_cafe(o):
    _cuchara(o, 0.135, 0.029, 0.043, hondo=0.0045)


@objeto("cucharita_espresso", "Cucharita de espresso", "cubertería", medidas=(0.022, 0.105, 0.0125), donde="en el plato de la taza de espresso", max_tris=160, v=2)
def cucharita_espresso(o):
    _cuchara(o, 0.105, 0.022, 0.032, hondo=0.0035)


@objeto("cuchara_servir", "Cuchara de servicio", "cubertería", medidas=(0.058, 0.25, 0.017), donde="en platones y ensaladeras", max_tris=170, v=2)
def cuchara_servir(o):
    _cuchara(o, 0.25, 0.058, 0.085, hondo=0.008)


@objeto("tenedor_servir", "Tenedor de servicio", "cubertería", medidas=(0.04, 0.25, 0.0145), donde="en platones", max_tris=100, v=2)
def tenedor_servir(o):
    _tenedor(o, 0.25, 0.04, dientes=3, ld=0.07)


@objeto("pala_pastel", "Pala de pastel", "cubertería", medidas=(0.058, 0.255, 0.024), donde="junto al postre para compartir", max_tris=110, v=2)
def pala_pastel(o):
    if o.fino:                                                 # del cuello a la pala en una sola curva; el canto izquierdo lleva la sierra para partir
        E = por_curva([(-0.026, 0.021, 0.0029, 0.0037), (-0.010, 0.0170, 0.0046, 0.0032), (0.002, 0.0085, 0.0120, 0.0025), (0.013, 0.0030, 0.0225, 0.0020), (0.026, 0.0017, 0.0284, 0.0017), (0.045, 0.0015, 0.0268, 0.0015), (0.085, 0.0014, 0.0168, 0.0014), (0.115, 0.0013, 0.0072, 0.0012), (0.1275, 0.0012, 0.0008, 0.0008)],
                      [-0.017, -0.010, -0.004, 0.002, 0.007, 0.013, 0.019, 0.026, 0.035, 0.045, 0.065, 0.085, 0.102, 0.115, 0.123, 0.1275])

        def corte(y, z, w, t):                                 # placa con canto, apenas honda al centro
            u = np.array([1, 0.62, 0.2, -0.2, -0.62, -1.0])
            h = min(0.0016, w * 0.06) * (1 - u ** 2)
            return np.vstack([np.column_stack([w * u, np.full(6, y), z - h + t / 2 * (1 - 0.35 * np.abs(u) ** 6)]), np.column_stack([w * u[::-1], np.full(6, y), z - h[::-1] - t / 2 * (1 - 0.35 * np.abs(u) ** 6)])]), [0.03, 0.12, 0.21, 0.29, 0.38, 0.47, 0.53, 0.62, 0.71, 0.79, 0.88, 0.97]
        asa = _mango_fino(-0.1275, -0.026, z1=0.021, sigue=[(-0.010, 0.0170, 0.0046, 0.0032)], k=12)[0]
        anillos(o, asa + [corte(*e) for e in E], ACERO, None, 42)
        _sello(o, asa, -0.1125, 0.0040)
        Q, T, n = [], [], 34
        for i, y in enumerate(np.linspace(0.034, 0.112, n)):
            x = -float(entre([e[0] for e in E], [e[2] for e in E], y))
            Q += [(x + 0.0020, y, 0.0021), (x - (0.0008 if i % 2 else 0.0001), y, 0.0013), (x + 0.0020, y, 0.0006)]
            if i:
                j = 3 * i
                T += [(j - 3, j + 1, j), (j - 3, j - 2, j + 1), (j - 2, j + 2, j + 1), (j - 2, j - 1, j + 2)]
        o.malla(Q, T, ACERO, None, 20)
        return
    forja(o, _mango(-0.1275, -0.026, z1=0.021) + [(-0.012, 0.018, 0.0036, 0.0036), (0.0, 0.0075, 0.012, 0.0026), (0.008, 0.0022, 0.026, 0.0018), (0.018, 0.0015, 0.029, 0.0015), (0.075, 0.0013, 0.0195, 0.0013), (0.118, 0.0012, 0.0062, 0.0011), (0.1275, 0.0012, 0.0010, 0.0008)], ACERO)


@objeto("pinzas_hielo", "Pinzas de hielo", "cubertería", medidas=(0.032, 0.17, 0.0135), donde="en la hielera", max_tris=120, v=2)
def pinzas_hielo(o):
    # una sola tira doblada: el lomo en U atrás, los brazos abren y acaban en garra
    lomo = [(-0.0788 - 0.0062 * math.sin(a), 0.0062 * math.cos(a)) for a in np.linspace(0, PI, 9 if o.fino else 5)]
    der = [tuple(p) for p in _pasa([(0.062, 0.0142), (0.030, 0.0118), (-0.030, 0.0080), (-0.0788, 0.0062)], 4 if o.fino else 1)]
    with o.en(0, 0, 0.0068, ry=90):
        o.cinta(der + lomo[1:-1] + [(y, -x) for y, x in der[::-1]], 0.0125, 0.0013, ACERO)
    for s in (-1, 1):                                         # la garra: puntas que cierran hacia adentro
        with o.en(s * 0.0142, 0.062, 0.0068, ry=90):
            if o.fino:                                         # palma curva con cinco dientes cortados en la misma lámina
                def garra(u, v):
                    x, d = (u - 0.5) * 2, abs(((u * 5) % 1.0) - 0.5) * 2 if u < 1 else 1.0
                    y = 0.0004 + 0.0231 * v - 0.0065 * d * max(0.0, v - 0.75) * 4
                    return (x * (0.00625 - 0.0008 * v), y, -s * (0.0072 * v ** 2.2 - 0.0016 * (1 - x * x) * math.sin(PI * v)) + s * 0.075 * y * (1 - v) ** 2)
                tela(o, garra, 10, 6, 0.0013, ACERO)
            else:
                o.barrido([(-0.002, 0, 0.0056, 0.0011), (0.012, -s * 0.0004, 0.0044, 0.0010), (0.0235, -s * 0.0058, 0.0020, 0.0004)], ACERO, k=1)


@objeto("palillos", "Palillos con su descanso", "cubertería", medidas=(0.04, 0.235, 0.0155), donde="frente al plato de sushi", max_tris=150, v=2)
def palillos(o):
    for s in (-1, 1):
        with o.en(s * 0.0045, 0, 0, rz=-s * 0.9), retoca(o, "madera_obj", veta=True):
            if o.fino:                                         # laca: punta redonda, cuerpo que se vuelve cuadrado hacia atrás y un anillo dorado con remate rojo
                z = lambda y: 0.0030 + 0.0088 * (y + 0.1175) / 0.234 + 0.0006

                def palo(y0, y1, n, tinte, mas=0.0):
                    A = []
                    for y in np.linspace(y0, y1, n):
                        t = (y + 0.1175) / 0.235
                        r, e = 0.0011 + 0.0025 * t + mas, 0.16 * min(1.0, max(0.0, t * 1.6 - 0.4))
                        g = 2 * PI * np.arange(12) / 12 + PI / 4
                        q = r * (1 + e * np.cos(4 * (g - PI / 4)))
                        A.append((np.column_stack([q * np.cos(g), np.full(12, y), z(y) + q * np.sin(g)]), np.arange(12) / 12))
                    anillos(o, A, "madera_obj", tinte, 40)
                palo(-0.1175, 0.080, 6, "ebano"); palo(0.080, 0.0825, 2, "#c79a45", 0.00012); palo(0.0825, 0.1160, 3, "#6d1a16"); palo(0.1160, 0.1175, 2, "#c79a45", -0.0001)
            else:
                o.tubo([(0, -0.1175, 0.0030), (0, 0.06, 0.0100), (0, 0.1165, 0.0118), (0, 0.1175, 0.0118)], [0.0011, 0.0027, 0.0036, 0.0030], "madera_obj", seg=5, color_="ebano")
    with o.en(0, 0.065, 0):                                   # descanso de loza: un guijarro con su silla
        def guijarro(u, v):
            a, b = 2 * PI * u, PI * v
            return (0.020 * math.cos(a) * math.sin(b), 0.0065 * math.sin(a) * math.sin(b), max(0.0, 0.0030 - 0.0036 * math.cos(b)) * (1 + 0.28 * abs(math.cos(a) * math.sin(b)) ** 2.2))
        o.rejilla(guijarro, 24 if o.fino else 8, 10 if o.fino else 4, "loza", "hueso")


# ── Vajilla ─────────────────────────────────────────────────────────────────────────────────────────────
def _esmalte(c, orilla, R, desde, fuerza=0.6):
    """Esmalte reactivo: donde se adelgaza —en el labio— se asoma el barro. Del radio `desde` al canto, y en manchas que no van parejas alrededor."""
    c, orilla = lib.color(c), lib.color(orilla)

    def f(P):
        r, a = np.hypot(P[:, 0], P[:, 1]), np.arctan2(P[:, 1], P[:, 0])
        t = np.clip((r - desde) / (R - desde), 0, 1) ** 1.5 * fuerza * (0.82 + 0.18 * np.sin(3 * a + 1.3 * np.sin(2 * a)))
        return c + (orilla - c) * t[:, None]
    return f


PLATINO = "#a39e92"          # el hilo que une a toda la vajilla blanca


def _plato(o, d, alto, ala=0.22, pie=0.56, mat="porcelana", seg=16, color_=None, pozo=0.004, filo=None, aro=None, batido=None):
    """Plato torneado: aro del pie, vuelo por debajo, labio redondo, ala que baja y pozo apenas hondo. `ala` = fracción del radio que ocupa el ala.
    `filo` pinta el labio; `aro` = un hilo de ese color pintado sobre el ala (platino mate: un espejo tan delgado parpadea al caminar)."""
    R = d / 2
    ri, rp, g = R * (1 - ala), R * pie, min(0.0045, 0.0028 + d * 0.005)
    n = lados(o, max(12, round(seg * 1.1)), 26 + round(d * 40))
    hombro = alto - 0.0042 - (alto - 0.012) * 0.35                                     # donde el ala se vuelve pozo
    caida = min(0.016, ri * 0.24)
    if o.fino:
        pf = [(rp - 0.0004, 0.0001, 1), (rp + 0.0020, 0.0032, 1), (ri + (R - ri) * 0.35, hombro - g * 0.62, 1), (R - 0.0010, alto - g * 0.80, 1), (R, alto - g * 0.35, 1)]
    else:
        pf = [(min(rp * 1.14, ri - caida), 0.0, 1), (R - 0.0006, alto - g * 0.6, 1)]     # el pie más afuera: así la panza no roza el pozo por debajo
    if mat == "loza" and isinstance(color_, str):
        color_ = _esmalte(color_, "#8a6a48", R, ri + (R - ri) * 0.45)
    pf += [(R - 0.0008, alto - 0.0003), (R - 0.0022, alto, 1), (ri + (R - ri) * 0.45, hombro + (alto - hombro) * 0.36), (ri + 0.001, hombro + 0.0004), (ri - caida * 0.45, pozo + (hombro - pozo) * 0.40), (ri - caida, pozo + 0.0008), (ri * 0.55, pozo + 0.0001), (0, pozo)]
    nf = 40 + round(d * 64)                                   # lados de la orilla, de cerca: 48 en el platito, 60 en el plato base
    if o.fino:                                                # el paso del ala al pozo lleva su aristita: es lo que hace leer el plato aunque sea blanco sobre blanco
        i = [k for k, q in enumerate(pf) if len(q) > 2][-1]
        pf = pf[:i + 1] + [(ri + 0.0016, hombro + 0.0011, 1), (ri + 0.0004, hombro + 0.0002, 1), (ri - caida * 0.45, pozo + (hombro - pozo) * 0.40), (ri - caida, pozo + 0.0006, 1), (ri * 0.50, pozo + 0.0001), (0, pozo)]
        with retoca(o, mat, batido) if batido else contextlib.nullcontext():
            q = perfil(o, pf, 0.00017)
            if batido:                                        # los golpes necesitan de dónde agarrarse: aros a cada centímetro y pico
                q = [p for a, b in zip(q[:-1], q[1:]) for p in [tuple(a + (b - a) * k / m) for a, b in [(np.array(a), np.array(b))] for m in [max(1, round(float(np.linalg.norm(b - a)) / 0.015 * sobrio()))] for k in range(m)]] + [q[-1]]
            vuelta(o, q, mat, nf, color_, 32)
    else:
        redondo(o, pf, mat, max(12, round(seg * 1.1)), color_, 0.0018, 70, 1.20)
    if filo:                                                  # filo de color en el labio (oro, azul talavera): pintado, monta el canto
        hilo = [(R + 0.0002, alto - g * 0.45), (R + 0.0001, alto - 0.0002), (R - 0.0022, alto + 0.0002), (R - 0.0052, alto - 0.0002 - 0.0052 * (alto - hombro) / (R - ri))]
        vuelta(o, hilo, "brillo", nf, filo) if o.fino else o.revolucion(hilo[1:], "brillo", n, filo)
    if aro and o.fino:
        ra, za = R - 0.0066, alto - 0.0066 * (alto - hombro) / (R - ri) * 0.86
        vuelta(o, [(ra + 0.0011, za + 0.00005), (ra, za + 0.00055), (ra - 0.0011, za - 0.00005)], "loza", nf, aro, 180)       # la porcelana no toma color: el hilo va en loza, que el puesto ya trae


def _cuenco(o, d, alto, mat="porcelana", seg=14, color_=None, pie=0.42, grosor=0.004, panza=0.0, dentro=None):
    """Tazón: aro del pie, pared que abre, labio redondo y pared interior (se ve por dentro)."""
    R = d / 2
    rp, g = R * pie, grosor
    fuera = [(rp - 0.004, 0.0022), (rp - 0.0022, 0.0, 1), (rp, 0.0), (rp + 0.0012, 0.0034, 1)] if o.fino else [(rp, 0.0, 1)]
    fuera += [(R * (0.46 + pie * 0.40 + panza * 0.8), alto * 0.17), (R * (0.80 + panza), alto * 0.44), (R * (0.94 + panza * 0.35), alto * 0.74), (R, alto - g * 0.45, 1)]
    labio = [(R - g * 0.18, alto - g * 0.08), (R - g * 0.5, alto), (R - g * 0.86, alto - g * 0.14), (R - g, alto - g * 0.6, 1)] if o.fino else [(R - g * 0.5, alto, 1), (R - g, alto - g * 0.5, 1)]
    den = [(R - g, alto - g * 0.6, 1), (R * (0.94 + panza * 0.35) - g, alto * 0.74), (R * (0.80 + panza) - g, alto * 0.46), (R * (0.46 + pie * 0.30 + panza * 0.7) - g, alto * 0.20 + g * 0.6), (rp * 0.72, g + 0.0030), (0, g + 0.002)]
    if o.fino:
        m = round(seg * 0.62) if o.ligero else round(seg * lib.FINO)
        m = round(m * 1.36 / 4) * 4
        if dentro is None:
            vuelta(o, perfil(o, fuera + labio + den[1:], 0.00015), mat, m, color_)
        else:
            vuelta(o, perfil(o, fuera + labio, 0.00020), mat, m, color_); vuelta(o, perfil(o, den, 0.00020), mat, m, dentro)
    elif dentro is None:
        redondo(o, fuera + labio + den[1:], mat, seg * 0.83 if o.ligero else seg, color_, 0.0026, mas=1.16, orilla=4.5)
    else:
        redondo(o, fuera + labio, mat, seg * 0.83 if o.ligero else seg, color_, 0.0026, mas=1.16, orilla=4.5)
        redondo(o, den, mat, seg * 0.83 if o.ligero else seg, dentro, 0.0026, mas=1.20)


def _asa(o, x, z0, z1, mat, vuelo=0.022, r=0.0035, color_=None, n=5, xb=None, boca=0.55):
    """Asa de taza o jarra en el lado +X: oreja que nace y muere abierta en la pared. `xb` = radio de la pared abajo, si el cuerpo se cierra."""
    h = z1 - z0
    ctrl = [(x - 0.003, 0, z1 - h * 0.02), (x + vuelo * 0.42, 0, z1 + h * 0.05), (x + vuelo * 0.92, 0, z1 - h * 0.12), (x + vuelo, 0, z0 + h * 0.58), (x + vuelo * 0.72, 0, z0 + h * 0.24), ((x if xb is None else xb) + vuelo * 0.28, 0, z0 + h * 0.06), ((x if xb is None else xb) - 0.003, 0, z0)]
    pts = _pasa(ctrl, 4 if o.fino else 1)
    if not o.fino:                                             # de lejos cuenta la curva, no lo redondo del grueso: un codo más y un lado menos
        q = _pasa(ctrl, 8); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        pts, n = np.column_stack([np.interp(np.linspace(0, s[-1], 9 if n > 4 else 7), s, q[:, c]) for c in range(3)]), max(4, n - 1)
    t = np.linspace(0, 1, len(pts))
    rs = r * (1 + boca * np.abs(2 * t - 1) ** 6 - 0.10 * np.sin(PI * t) + (0.38 * np.abs(2 * t - 1) ** 11 if o.fino and boca > 0.2 else 0))     # de cerca, la barbotina que la pega al cuerpo
    o.tubo([tuple(p) for p in pts], rs, mat, seg=n, color_=color_, tapas=False, aplasta=1.25, suave=80 if o.fino else 120)


@objeto("plato_base", "Plato base (bajo plato)", "vajilla", medidas=(0.32, 0.32, 0.016), donde="debajo del plato llano, en cada puesto", max_tris=110, v=2)
def plato_base(o):
    _plato(o, 0.32, 0.016, ala=0.3, mat="loza", color_="#3d4a4c", pie=0.6)


@objeto("plato_base_laton", "Plato base de latón martelé", "vajilla", medidas=(0.32, 0.32, 0.014), donde="puestos de gala", max_tris=110, v=2)
def plato_base_laton(o):
    def golpes(P, N):                                          # martelé: cada golpe deja su huella; el fondo, más tranquilo que el ala
        r = np.hypot(P[:, 0], P[:, 1])
        return P, N + np.random.default_rng(41).normal(0, 1, N.shape) * (0.05 + 0.09 * np.clip((r - 0.10) / 0.05, 0, 1))[:, None]
    _plato(o, 0.32, 0.014, ala=0.26, mat="laton", pie=0.6, batido=golpes)


@objeto("plato_llano", "Plato llano", "vajilla", medidas=(0.27, 0.27, 0.022), donde="al centro del puesto", max_tris=110, v=2)
def plato_llano(o):
    _plato(o, 0.27, 0.022, aro=PLATINO)


@objeto("plato_hondo", "Plato hondo de pasta", "vajilla", medidas=(0.235, 0.235, 0.042), donde="para sopas, pastas y arroces", max_tris=150, v=2)
def plato_hondo(o):
    _plato(o, 0.235, 0.042, ala=0.3, pozo=0.006, aro=PLATINO)


@objeto("plato_pan", "Plato de pan", "vajilla", medidas=(0.16, 0.16, 0.016), donde="arriba a la izquierda del puesto", max_tris=80, v=2)
def plato_pan(o):
    _plato(o, 0.16, 0.016, seg=12)


@objeto("plato_postre", "Plato de postre", "vajilla", medidas=(0.21, 0.21, 0.018), donde="para postres y entradas", max_tris=90, v=2)
def plato_postre(o):
    _plato(o, 0.21, 0.018, seg=14, aro=PLATINO)


@objeto("plato_presentacion", "Plato de presentación con filo de oro", "vajilla", medidas=(0.3, 0.3, 0.022), donde="platillos estrella", max_tris=230, v=2)
def plato_presentacion(o):
    _plato(o, 0.30, 0.022, ala=0.34, filo="oro")


@objeto("plato_trinche_negro", "Plato de gres negro", "vajilla", medidas=(0.26, 0.26, 0.024), donde="crudos, tiraditos y sushi", max_tris=110, v=2)
def plato_trinche_negro(o):
    _plato(o, 0.26, 0.024, ala=0.08, mat="loza", color_="#1d1d1f", pozo=0.005)


@objeto("plato_talavera", "Plato de talavera azul", "vajilla", medidas=(0.25, 0.25, 0.024), donde="cocina mexicana", max_tris=190, v=2)
def plato_talavera(o):
    _plato(o, 0.25, 0.024, mat="loza", color_="#f1ede2", filo="#1d4e9a")
    if not o.fino:
        return
    # pintado a mano: guirnalda de pétalos y puntos en el ala, y una flor al centro. Pinceladas que nunca salen iguales
    R, ri, alto, ho = 0.125, 0.125 * 0.78, 0.024, 0.024 - 0.0042 - 0.0042
    sube = lambda r: 0.0042 if r < ri * 0.8 else ho + 0.0014 + (alto - ho - 0.0010) * max(0.0, (r - ri) / (R - ri)) ** 1.15

    def pincelada(r, a, largo, ancho, giro, tinte, gota=0.35):
        """Una gota de pincel acostada en el plato: nace redonda y se va en punta."""
        cx, cy, g = r * math.cos(a), r * math.sin(a), a + giro
        P = []
        for t, w in ((0.0, 0.0), (0.10, 0.62), (gota, 1.0), (0.68, 0.62), (1.0, 0.0)):
            for q in ((-1, 1) if w else (0,)):
                x, y = cx + largo * (t - 0.5) * math.cos(g) - q * w * ancho / 2 * math.sin(g), cy + largo * (t - 0.5) * math.sin(g) + q * w * ancho / 2 * math.cos(g)
                P.append((x, y, sube(math.hypot(x, y)) + 0.00022))
        o.malla(P, [(0, 1, 2), (1, 3, 4), (1, 4, 2), (3, 5, 6), (3, 6, 4), (5, 7, 6)], "loza", tinte, 180)
    azul, claro, sol, verde = "#1b4793", "#4f86c6", "#d79a2b", "#4b7d4a"
    m = R - 0.0150
    for i in range(12):
        a = 2 * PI * i / 12
        v = 1 + 0.07 * math.sin(i * 2.7)
        for giro, tinte, dr in ((0.0, azul, 0.0), (0.85, claro, -0.0010), (-0.85, claro, -0.0010)):
            pincelada(m + dr, a + giro * 0.040, 0.0190 * v, 0.0074, giro, tinte)
        pincelada(m - 0.0008, a + PI / 12, 0.0066, 0.0060, 0.3 * i, sol, 0.5)
        for s in (-1, 1):
            pincelada(m + 0.0055 * s, a + PI / 12 + 0.036 * s, 0.0120, 0.0042, PI / 2 + 0.5 * s, verde)
    for i in range(8):
        a = 2 * PI * i / 8 + 0.1
        pincelada(0.0165, a, 0.0220 * (1 + 0.05 * math.sin(i * 3.1)), 0.0098, 0, azul, 0.62)
        pincelada(0.0370, a + PI / 8, 0.0130, 0.0050, PI, claro)
        pincelada(0.0300, a + PI / 8, 0.0055, 0.0040, 0, sol, 0.5)
    vuelta(o, [(0.0052, 0.0043), (0.0040, 0.00475), (0, 0.0050)], "loza", 16, sol)
    vuelta(o, [(0.0508, 0.0043), (0.0499, 0.0047), (0.0490, 0.0043)], "loza", 48, azul, 180)


@objeto("plato_rectangular", "Plato rectangular de pizarra", "vajilla", medidas=(0.30, 0.14, 0.012), donde="tacos, tostadas, sushi", max_tris=50, v=2)
def plato_rectangular(o):
    n = 40 if o.fino else 8                                   # laja partida a mano: la orilla no es una regla y el canto se hojea

    def borde(z, sem, q):
        P = []
        for i in range(n):
            t = 4 * i / n
            k, f = int(t), t - int(t)
            x, y = [(-0.5 + f, -0.5), (0.5, -0.5 + f), (0.5 - f, 0.5), (-0.5, 0.5 - f)][k]
            d = 0.0014 * (math.sin(i * 2.7 + sem) + 0.6 * math.sin(i * 5.3 + sem * 2)) - 0.0014 if o.fino else 0.0
            P.append((x * (0.30 - q + d * 2 * (k % 2)), y * (0.14 - q + d * 2 * (1 - k % 2)), z))
        return P
    aros = [borde(0.0, 1.0, 0.004), borde(0.0045, 2.0, 0.0), borde(0.0085, 3.1, 0.002), borde(0.0120, 1.4, 0.0045)] if o.fino else [borde(0.0, 1, 0.003), borde(0.0105, 1, 0.0), borde(0.012, 1, 0.004)]
    P = [p for a in aros for p in a] + [(0, 0, 0.012)]
    T = [t for r in range(len(aros) - 1) for i in range(n) for t in ((r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n), (r * n + i, (r + 1) * n + (i + 1) % n, (r + 1) * n + i))]
    T += [((len(aros) - 1) * n + i, (len(aros) - 1) * n + (i + 1) % n, len(P) - 1) for i in range(n)]
    o.malla(P, T, "piedra_obj", "#2c2d30", 22)


@objeto("tazon_sopa", "Tazón de sopa", "vajilla", medidas=(0.15, 0.15, 0.07), donde="sopas y caldos", max_tris=170, v=2)
def tazon_sopa(o):
    _cuenco(o, 0.15, 0.07, seg=lados(o, 16, 42))


@objeto("tazon_barro", "Cazuelita de barro", "vajilla", medidas=(0.194, 0.16, 0.06), donde="pozole, birria, frijoles", max_tris=260, v=2)
def tazon_barro(o):
    _cuenco(o, 0.16, 0.06, mat="loza", color_="terracota", dentro="#7a3a22", pie=0.5, seg=lados(o, 16, 42), grosor=0.006)
    for s in (0, 180):                                        # orejitas pellizcadas
        with o.en(rz=s):
            o.tubo([tuple(p) for p in _pasa([(0.074, -0.014, 0.046), (0.090, -0.009, 0.049), (0.0925, 0, 0.050), (0.090, 0.009, 0.049), (0.074, 0.014, 0.046)], 3 if o.fino else 1)], 0.0042, "loza", seg=5, color_="terracota", tapas=False)


@objeto("taza_cafe", "Taza de café", "vajilla", medidas=(0.11, 0.085, 0.065), donde="sobre su plato, a la derecha", max_tris=210, v=2)
def taza_cafe(o):
    _cuenco(o, 0.085, 0.065, seg=lados(o, 14, 40), pie=0.55, panza=0.10, grosor=0.0030)
    _asa(o, 0.041, 0.016, 0.050, "porcelana", r=0.0031, vuelo=0.0235, xb=0.0335)


@objeto("plato_taza", "Plato de taza", "vajilla", medidas=(0.15, 0.15, 0.016), donde="debajo de la taza de café", max_tris=80, v=2)
def plato_taza(o):
    _plato(o, 0.15, 0.016, ala=0.36, seg=12, aro=PLATINO)


@objeto("taza_espresso", "Taza de espresso", "vajilla", medidas=(0.078, 0.06, 0.052), donde="sobre su platito", max_tris=140, v=2)
def taza_espresso(o):
    _cuenco(o, 0.06, 0.052, seg=lados(o, 13, 36), pie=0.6, panza=0.12, grosor=0.0036)
    _asa(o, 0.029, 0.012, 0.040, "porcelana", vuelo=0.0170, r=0.0026, xb=0.0240)


@objeto("plato_espresso", "Platito de espresso", "vajilla", medidas=(0.115, 0.115, 0.014), donde="debajo de la taza de espresso", max_tris=80, v=2)
def plato_espresso(o):
    _plato(o, 0.115, 0.014, ala=0.36, seg=12, aro=PLATINO)


@objeto("taza_consome", "Taza de consomé de dos asas", "vajilla", medidas=(0.157, 0.11, 0.055), donde="consomés y cremas", max_tris=220, v=2)
def taza_consome(o):
    _cuenco(o, 0.11, 0.055, seg=lados(o, 14, 40), pie=0.5, panza=0.1, grosor=0.0034)
    for g in (0, 180):
        with o.en(rz=g):
            _asa(o, 0.054, 0.017, 0.043, "porcelana", vuelo=0.0215, r=0.0030, n=4, xb=0.0420)


@objeto("salsera", "Salsera de porcelana", "vajilla", medidas=(0.21, 0.088, 0.070), donde="con carnes y pescados", max_tris=260, v=2)
def salsera(o):
    # cuerpo de barco: óvalo que se estira hacia el pico (−X) y sube; el asa atrás (+X)
    nu, zs = (46, (0.0, 0.10, 0.28, 0.50, 0.75, 1.0)) if o.fino else (12, (0.0, 0.30, 1.0))

    def pared(a, t, g=0.0, sube=0.0):
        r = 0.030 + 0.0145 * math.sin(PI / 2 * min(1.0, t * 1.15)) - g
        pico = max(0.0, -math.cos(a)) ** 5
        x = 1.62 * r * math.cos(a) - (0.026 + 0.008 * t) * pico * t ** 1.5
        y = r * math.sin(a) * (1 - 0.40 * max(0.0, -math.cos(a)) ** 3 * t)
        return (x, y, 0.012 + t * (0.040 + 0.017 * pico + 0.005 * max(0.0, math.cos(a)) ** 3) + sube)
    G = [2 * PI * i / nu for i in range(nu)]
    aros = [[pared(a, t) for a in G] for t in zs] + [[pared(a, 1.0, 0.0016, 0.0008) for a in G]] + [[pared(a, t, 0.0032) for a in G] for t in zs[:0:-1]]
    P, T, m = [p for a in aros for p in a] + [(0, 0, 0.0150)], [], len(aros) - 1
    for i in range(nu):
        j = (i + 1) % nu
        for r in range(m):
            T += [(r * nu + i, r * nu + j, (r + 1) * nu + j), (r * nu + i, (r + 1) * nu + j, (r + 1) * nu + i)]
        T.append((m * nu + i, m * nu + j, len(P) - 1))
    o.malla(P, T, "porcelana", None, 75)
    with o.en(s=(1.55, 1.0, 1.0)):
        o.revolucion(perfil(o, [(0.026, 0.0, 1), (0.0275, 0.0012), (0.0225, 0.0060), (0.0235, 0.0100), (0.0300, 0.0130)]), "porcelana", lados(o, 10, 32))
    _asa(o, 0.069, 0.018, 0.054 if o.fino else 0.056, "porcelana", vuelo=0.030, r=0.0032, xb=0.0540, n=6 if o.fino else 5)


@objeto("ramekin", "Ramekin (salsera individual)", "vajilla", medidas=(0.07, 0.07, 0.035), donde="salsas, mantequilla, guarniciones", max_tris=100, v=2)
def ramekin(o):
    with retoca(o, "porcelana", estrias(24, 0.0016, 0.004, 0.027) if o.fino else None):
        curva = [(0.0305, 0.0, 1), (0.0330, 0.0018), (0.0340, 0.0045), (0.0342, 0.0265)] + ([(0.0342, 0.0275, 1), (0.0350, 0.0285)] if o.fino else []) + [(0.0350, 0.0335, 1), (0.0335, 0.0350), (0.0318, 0.0335, 1), (0.0308, 0.0085), (0.0270, 0.0055, 1), (0, 0.0050)]
        if o.fino:
            o.revolucion(con_aros(perfil(o, curva), (0.004, 0.008, 0.023, 0.0265)), "porcelana", lados(o, 12, 72))
        else:
            redondo(o, curva, "porcelana", 12, None, 0.0012, mas=1.18, orilla=4.5)


@objeto("copa_coctel_mariscos", "Copa de coctel de mariscos", "vajilla", medidas=(0.12, 0.12, 0.15), donde="coctel de camarón", max_tris=160, v=2)
def copa_coctel_mariscos(o):
    _cristal(o, [(4.0, 0), (4.05, 0.3), (2.0, 0.8), (0.95, 1.8), (0.85, 3.6), (1.6, 4.8), (3.4, 6.4), (5.0, 9.0), (5.7, 12.4), (6.0, 15.0)], [(0, 5.2), (1.6, 5.4), (3.2, 6.8), (4.8, 9.2), (5.5, 12.4), (5.8, 15.0)], 15)


# ── Cristalería ─────────────────────────────────────────────────────────────────────────────────────────
# Los mismos perfiles que las bebidas servidas (web/mundo/js/objetos/bebidas_vasos.js, en centímetros [radio, altura]): una copa vacía y una servida son la misma copa.
# De lejos va la pared de afuera con su labio; de cerca, las dos caras del cristal, el fondo macizo y el labio pulido.
COPAS = {
    "agua": ([(3.5, 0), (3.55, 0.22, 1), (1.4, 0.55), (0.48, 1.3), (0.42, 3.6), (0.55, 5.4), (2.0, 6.0), (3.7, 7.8), (4.1, 10.2), (3.9, 13.6), (3.65, 16.0)], [(0, 6.05), (1.85, 6.3), (3.55, 7.95), (3.96, 10.2), (3.77, 13.6), (3.53, 16.0)]),
    "tinto": ([(3.8, 0), (3.85, 0.2, 1), (1.4, 0.5), (0.4, 1.3), (0.34, 5), (0.42, 9.4), (2.0, 10.0), (4.1, 12.2), (4.7, 15.0), (4.3, 19.2), (3.6, 22.4)], [(0, 10.0), (1.9, 10.25), (3.98, 12.35), (4.58, 15.0), (4.2, 19.2), (3.51, 22.4)]),
    "blanco": ([(3.5, 0), (3.55, 0.2, 1), (1.3, 0.5), (0.4, 1.3), (0.34, 5), (0.42, 8.6), (1.7, 9.2), (3.5, 11.2), (4.0, 13.8), (3.6, 17.6), (3.15, 20.2)], [(0, 9.2), (1.6, 9.45), (3.38, 11.35), (3.88, 13.8), (3.5, 17.6), (3.06, 20.2)]),
    "flauta": ([(3.2, 0), (3.25, 0.22, 1), (1.2, 0.55), (0.42, 1.3), (0.36, 5), (0.5, 8), (1.4, 9.6), (2.3, 12.5), (2.7, 16), (2.65, 19.5), (2.45, 22.5)], [(0, 8.8), (0.5, 9.0), (1.3, 10.1), (2.18, 12.7), (2.58, 16), (2.53, 19.5), (2.35, 22.5)]),
    "martini": ([(3.7, 0), (3.75, 0.22, 1), (1.4, 0.55), (0.42, 1.3), (0.36, 5), (0.42, 9.0), (0.9, 9.7), (3.4, 13.0), (5.75, 16.2)], [(0, 9.75), (0.7, 10.0), (3.25, 13.15), (5.6, 16.2)]),
    "margarita": ([(3.7, 0), (3.75, 0.25, 1), (1.6, 0.6), (0.55, 1.2), (0.45, 4.2), (0.6, 6.4), (1.7, 6.9), (2.6, 7.7), (2.95, 9.0), (3.3, 9.9), (4.9, 10.8), (5.7, 12.2), (5.85, 13.6)], [(0, 7.1), (1.6, 7.3), (2.4, 8.0), (2.75, 9.1), (3.15, 10.1), (4.75, 11.0), (5.55, 12.3), (5.7, 13.6)]),
    "balon": ([(3.8, 0), (3.85, 0.22, 1), (1.5, 0.55), (0.5, 1.3), (0.44, 4.2), (0.55, 6.6), (2.6, 7.2), (4.9, 9.4), (5.5, 12.4), (5.0, 16.0), (4.5, 18.6)], [(0, 7.15), (2.45, 7.5), (4.75, 9.55), (5.36, 12.4), (4.87, 16.0), (4.38, 18.6)]),
    "rocas": ([(3.5, 0), (3.75, 0.25), (3.95, 2.0), (4.15, 6.0), (4.25, 9.2)], [(0, 1.55), (3.2, 1.6), (3.62, 2.0), (3.9, 6.0), (4.03, 9.2)]),
    "highball": ([(2.95, 0), (3.15, 0.22), (3.25, 2), (3.35, 9), (3.45, 15.2)], [(0, 1.0), (2.8, 1.05), (3.05, 1.5), (3.17, 9), (3.28, 15.2)]),
    "jugo": ([(2.7, 0), (2.95, 0.22), (3.05, 2), (3.3, 7), (3.5, 11.4)], [(0, 0.9), (2.6, 0.95), (2.87, 1.4), (3.13, 7), (3.34, 11.4)]),
    "pinta": ([(2.9, 0), (3.1, 0.25), (3.25, 3), (3.75, 9.5), (4.15, 11.4), (4.1, 12.6), (4.3, 15)], [(0, 0.9), (2.75, 1.0), (3.08, 3), (3.58, 9.5), (3.98, 11.4), (3.93, 12.6), (4.14, 15)]),
    "tarro": ([(3.9, 0), (4.15, 0.3), (4.25, 2), (4.3, 8), (4.3, 11), (4.4, 14)], [(0, 1.5), (3.4, 1.55), (3.75, 2.1), (3.8, 8), (3.85, 11), (4.0, 14)]),
    "caballito": ([(1.75, 0), (1.9, 0.18), (1.95, 1.6), (2.2, 5), (2.4, 7.6)], [(0, 1.7), (1.5, 1.75), (1.68, 2.1), (2.0, 5), (2.22, 7.6)]),
    "veladora": ([(2.5, 0), (2.7, 0.2), (2.85, 1.8), (3.0, 4.5), (3.05, 6.4)], [(0, 1.1), (2.3, 1.15), (2.6, 1.7), (2.78, 4.5), (2.85, 6.4)]),
}


def _cristal(o, fuera, dentro, n=13, mat="cristal", color_=None, d=None, alto=None, tallado=None, nf=30, tol=0.00022, piso=True, mas=None):
    """Copa o vaso a partir de sus dos perfiles en centímetros. `d`, `alto` = medidas reales (estira el perfil). `tallado` = (cuántas caras planas, z0, z1) en metros."""
    kr, kz = (d / 2 / max(p[0] for p in fuera) if d else 0.01), (alto / fuera[-1][1] if alto else 0.01)
    F, D = ([(p[0] * kr, p[1] * kz) + tuple(p[2:]) for p in q] for q in (fuera, dentro))
    (rb, zb), rd = F[-1][:2], D[-1][0]
    g = rb - rd
    if o.fino:
        if piso and F[0][1] < 1e-6:                                            # por debajo el pie y el culo van hundidos: esa segunda cara es la que hace el aro de luz en la base
            r0, h = F[0][0], min(0.0026, D[0][1] * 0.30)
            F = [(0.0002, h), (r0 * 0.55, h * 0.72), (r0 * 0.86, h * 0.16), (r0 * 0.94, 0.0)] + F
        pf = perfil(o, F[:-1] + [(rb, zb - g * 0.45, 1), (rb - g * 0.16, zb - g * 0.10), (rb - g * 0.5, zb), (rb - g * 0.84, zb - g * 0.10), (rd, zb - g * 0.45, 1)] + D[-2:0:-1] + [D[0]], tol)
        if tallado:
            facetado(o, pf, *tallado, mat, color_)
        else:                                                 # la boca con el doble de lados que antes; el tallo, con los que le bastan
            vuelta(o, pf, mat, cuantos(o, n, round(nf * 1.45 / 4) * 4), color_)
        return
    redondo(o, F[:-1] + [(rb, zb - 0.0006, 1), (rb - g * 0.7, zb, 1), (rd, zb - 0.0022)], mat, n, color_, 0.0030, mas=mas or (1.34 if len(F) < 8 else 1.16))
    if F[-1][1] < D[0][1] * 12 or len(F) < 8:                 # en los vasos se ve el fondo grueso
        o.revolucion([(D[1][0], D[1][1]), (0, D[0][1])], mat, lados(o, n, nf), color_)


def _copa(o, clave, d, alto, n=12, nf=30, liquido=None, nivel=0.4, **k):
    _cristal(o, *COPAS[clave], n=n, nf=nf, d=d, alto=alto, **k)
    if liquido is not None:
        kr, kz = d / 2 / max(p[0] for p in COPAS[clave][0]), alto / COPAS[clave][0][-1][1]
        _liquido(o, [(r * kr, z * kz) for r, z in COPAS[clave][1]], liquido, nivel, lados(o, n, nf), mete=0.0002)


def _liquido(o, pared, color_, nivel, seg=10, mete=0.0012):
    """Líquido que llena un recipiente hasta `nivel` (0..1 de su altura), siguiendo la pared interior; de cerca sube apenas por el vidrio (menisco)."""
    z0, z1 = pared[0][1], pared[-1][1]
    zn = z0 + (z1 - z0) * nivel
    pf = []
    for (ra, za), (rb, zb) in zip(pared[:-1], pared[1:]):
        if za >= zn:
            break
        pf.append((max(ra - mete, 0.0005), za + mete))
        if zb >= zn:
            t = (zn - za) / (zb - za)
            pf.append((max(ra + (rb - ra) * t - mete, 0.0006), zn))
    if o.fino and pf[-1][0] > 0.006:
        r = pf[-1][0]
        pf[-1] = (r, zn + 0.0007)
        pf += [(r - 0.0010, zn + 0.0002), (r - 0.0026, zn)]
    pf.append((0, zn))
    o.revolucion(pf, "liquido", seg, color_, suave=50)


def _vaso(o, alto, d_boca, d_base, seg=10, culo=0.012, liquido=None, nivel=0.7, mat="cristal", color_=None):
    """Vaso con fondo grueso; de cerca, con las dos caras de la pared y el labio redondo."""
    rb, r0 = d_boca / 2, d_base / 2
    g = max(0.0014, d_boca * 0.022)
    rm = r0 + (rb - r0) * 0.5
    if o.fino:
        pf = [(r0 * 0.9, 0), (r0 * 0.985, 0.0011), (r0, 0.0036), (rm, alto * 0.5), (rb, alto - g * 0.5), (rb - g * 0.2, alto - g * 0.08), (rb - g * 0.6, alto), (rb - g, alto - g * 0.5), (rm - g, alto * 0.5), (r0 - g * 0.9, culo + 0.004), (r0 - g - 0.0022, culo + 0.0008), (0, culo)]
        o.revolucion(pf, mat, seg, color_)
    else:
        o.revolucion([(r0 * 0.9, 0), (r0, 0.003), (rm, alto * 0.5), (rb, alto - 0.0008), (rb - g, alto)], mat, seg, color_)
        o.revolucion([(r0 - 0.002, culo), (0, culo)], mat, seg, color_)                   # el fondo por dentro
    if liquido is not None:
        _liquido(o, [(r0 - g - 0.0008, culo), (rm - g, alto * 0.5), (rb - g, alto)], liquido, nivel, seg, mete=0.0003)


def _hielos(o, n, r, z, lado=0.022):
    for i in range(n):
        a = i * 2.4
        l = lado * (1 - 0.14 * (i % 3) / 2)
        with o.en(r * math.cos(a) * 0.55, r * math.sin(a) * 0.55, z + (i % 2) * lado * 0.5, rz=a * 40, rx=18 * (i % 3 - 1)):
            o.caja(l, l, l * 0.92, "cristal", r=l * 0.16 if o.fino else 0)


@objeto("copa_agua", "Copa de agua", "cristalería", medidas=(0.085, 0.085, 0.17), donde="arriba del cuchillo", max_tris=180, v=2)
def copa_agua(o):
    _copa(o, "agua", 0.085, 0.17, tol=0.00034, piso=False)


@objeto("copa_tinto", "Copa de vino tinto", "cristalería", medidas=(0.095, 0.095, 0.225), donde="a la derecha de la copa de agua", max_tris=180, v=2)
def copa_tinto(o):
    _copa(o, "tinto", 0.095, 0.225, tol=0.00034, piso=False)


@objeto("copa_blanco", "Copa de vino blanco", "cristalería", medidas=(0.08, 0.08, 0.205), donde="a la derecha de la copa de tinto", max_tris=180, v=2)
def copa_blanco(o):
    _copa(o, "blanco", 0.08, 0.205, tol=0.00034, piso=False)


@objeto("copa_flauta", "Copa flauta", "cristalería", medidas=(0.066, 0.066, 0.23), donde="brindis y espumosos", max_tris=150, v=2)
def copa_flauta(o):
    _copa(o, "flauta", 0.066, 0.23, n=12, nf=28)


@objeto("copa_martini", "Copa de martini", "cristalería", medidas=(0.115, 0.115, 0.17), donde="barra y mesas de coctel", max_tris=130, v=2)
def copa_martini(o):
    _copa(o, "martini", 0.115, 0.17, n=16, nf=36)


@objeto("copa_margarita", "Copa margarita", "cristalería", medidas=(0.115, 0.115, 0.16), donde="barra y mesas de coctel", max_tris=240, v=2)
def copa_margarita(o):
    _copa(o, "margarita", 0.115, 0.16, n=16, nf=36)


@objeto("copa_cognac", "Copa globo", "cristalería", medidas=(0.1, 0.1, 0.19), donde="ginebras y digestivos", max_tris=160, v=2)
def copa_cognac(o):
    _copa(o, "balon", 0.1, 0.19, n=13, nf=34, mas=1.32)


@objeto("vaso_old_fashioned", "Vaso old fashioned", "cristalería", medidas=(0.085, 0.085, 0.09), donde="barra: whisky, negroni, mezcal derecho", max_tris=50, v=2)
def vaso_old_fashioned(o):
    _copa(o, "rocas", 0.085, 0.09, tallado=(10, 0.0045, 0.056))


@objeto("vaso_highball", "Vaso highball", "cristalería", medidas=(0.068, 0.068, 0.15), donde="tragos largos, agua, refrescos", max_tris=50, v=2)
def vaso_highball(o):
    _copa(o, "highball", 0.068, 0.15, n=13)


@objeto("vaso_agua", "Vaso de agua", "cristalería", medidas=(0.08, 0.08, 0.105), donde="mesas informales y habitaciones", max_tris=50, v=2)
def vaso_agua(o):
    _copa(o, "jugo", 0.08, 0.105)


@objeto("vaso_cervecero", "Vaso cervecero (pinta)", "cristalería", medidas=(0.085, 0.085, 0.16), donde="barra y terraza", max_tris=50, v=2)
def vaso_cervecero(o):
    _copa(o, "pinta", 0.085, 0.16)


@objeto("tarro_cerveza", "Tarro de cerveza escarchado", "cristalería", medidas=(0.128, 0.09, 0.14), donde="bar de playa", max_tris=130, v=2)
def tarro_cerveza(o):
    _copa(o, "tarro", 0.09, 0.14, tallado=(10, 0.0115, 0.098))
    _asa(o, 0.043, 0.030, 0.108, "cristal", vuelo=0.036, r=0.0062, n=6)


@objeto("caballito", "Caballito tequilero", "cristalería", medidas=(0.045, 0.045, 0.085), donde="tequila derecho, con su sangrita", max_tris=40, v=2)
def caballito(o):
    _copa(o, "caballito", 0.045, 0.085, n=11, nf=26)


@objeto("copita_mezcal", "Copita veladora de mezcal", "cristalería", medidas=(0.058, 0.058, 0.06), donde="mezcal, con naranja y sal de gusano", max_tris=50, v=2)
def copita_mezcal(o):
    _copa(o, "veladora", 0.058, 0.06, n=12, nf=28, tallado=(10, 0.0040, 0.042))


@objeto("jicara", "Jícara para mezcal", "cristalería", medidas=(0.087, 0.086, 0.047), donde="mezcal a la antigua, sobre su aro de palma", max_tris=230, v=2)
def jicara(o):
    n = 3 if o.fino else 1                                    # aro de palma: tres vueltas de cordón
    for i in range(n):
        q = 0.0024 if n > 1 else 0.0040
        o.tubo([((0.0318 if n > 1 else 0.0296) * math.cos(a) * (1 + 0.02 * i), (0.0318 if n > 1 else 0.0296) * math.sin(a) * (1 + 0.02 * i), q + i * 0.0030) for a in np.linspace(0, 2 * PI, 26 if n > 1 else 10, endpoint=False)], q, "mimbre", 5, "#b89a62", cerrado=True)
    pf = [(0.012, 0.0052), (0.024, 0.0075), (0.0345, 0.0165), (0.0415, 0.0310), (0.0430, 0.0445, 1)]
    if o.fino:
        pf += [(0.0424, 0.0458), (0.0412, 0.0455, 1)]
    pf += [(0.0408, 0.0445, 1), (0.0392, 0.0315), (0.0320, 0.0195), (0.0220, 0.0120), (0, 0.0100)]

    def guaje(P, N):                                          # el guaje nunca sale redondo: apenas ovalado y con la boca ondulada
        a = np.arctan2(P[:, 1], P[:, 0])
        q = 1 + 0.012 * np.cos(2 * a + 0.6) + 0.006 * np.cos(3 * a)
        P = P * np.column_stack([q, q, np.ones(len(a))])
        P[:, 2] += 0.0011 * np.sin(2 * a + 1.0) * np.clip((P[:, 2] - 0.02) / 0.02, 0, 1)
        return P, N
    with retoca(o, "satinado", guaje):
        curva = perfil(o, pf, 0.00016, 0.002)

        def tono(P):                                           # por fuera laqueada y oscura; por dentro, la madera clara del fruto
            r = np.hypot(P[:, 0], P[:, 1]); den = r < np.interp(P[:, 2], [0.010, 0.0195, 0.0315, 0.0445, 0.0456], [0.0235, 0.0337, 0.0405, 0.0420, 0.0420])
            return np.array([mezcla("#8f6233" if d else "#6a4222", "#4d2f17", min(1.0, max(0.0, 0.30 + 0.16 * math.sin(5 * math.atan2(p[1], p[0]) + 90 * p[2]) + (0.45 if p[2] > 0.0448 else 0.0)))) for p, d in zip(P, den)])
        if not o.fino:
            o.revolucion(curva, "satinado", lados(o, 14, 32), tono)
        else:
            vuelta(o, curva, "satinado", 52, tono)
            fuera = curva[:int(np.argmax([q[0] for q in curva])) + 1]          # la greca raspada a navaja: se asoma el guaje claro
            zs = np.array([q[1] for q in fuera]); rs = np.array([q[0] for q in fuera])
            en = lambda a, z: ((np.interp(z, zs, rs) + 0.00030) * math.cos(a), (np.interp(z, zs, rs) + 0.00030) * math.sin(a), z)

            def raya(p, q, g=0.00055, m=1):
                (a0, z0), (a1, z1) = p, q
                L = math.hypot((a1 - a0) * 0.041, z1 - z0); da, dz = -(z1 - z0) / L * g / 0.041, (a1 - a0) * 0.041 / L * g
                P = [en(a0 + (a1 - a0) * i / m + s_ * da, z0 + (z1 - z0) * i / m + s_ * dz) for i in range(m + 1) for s_ in (-1, 1)]
                o.malla(P, [t for i in range(m) for t in ((2 * i, 2 * i + 2, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 1))], "satinado", "#c39a62", 180)
            for z in (0.0285, 0.0395):
                raya((0, z), (2 * PI, z), 0.0004, 52)
            for i in range(26):
                a0, a1, a2 = (2 * PI * (i + k) / 26 for k in (0, 0.5, 1))
                raya((a0, 0.0300), (a1, 0.0380)); raya((a1, 0.0380), (a2, 0.0300))
                raya((a1 - 0.028, 0.0305), (a1, 0.0338), 0.0004); raya((a1, 0.0338), (a1 + 0.028, 0.0305), 0.0004)


@objeto("decantador", "Decantador de vino", "cristalería", medidas=(0.21, 0.21, 0.24), donde="mesa de servicio o centro de mesa con tinto", max_tris=390, v=2)
def decantador(o):
    fuera = [(5.6, 0), (8.6, 0.5), (10.35, 2.2), (9.9, 4.2), (6.6, 7.0), (3.6, 9.8), (2.35, 13.0), (2.05, 17.5), (2.35, 21.0), (3.5, 24.0)]
    dentro = [(0, 1.4), (5.0, 0.9), (8.4, 1.0), (10.1, 2.4), (9.65, 4.1), (6.4, 6.85), (3.4, 9.7), (2.17, 13.0), (1.87, 17.5), (2.15, 21.0), (3.33, 24.0)]
    _cristal(o, fuera, dentro, n=15, nf=40, d=0.207)
    _liquido(o, [(0.0500, 0.0095), (0.0840, 0.0105), (0.1000, 0.0240), (0.0955, 0.0410), (0.0640, 0.0680)], "vino_tinto", 0.60, lados(o, 15, 40), mete=0.0004)


@objeto("jarra_agua", "Jarra de agua con hielo", "cristalería", medidas=(0.17, 0.12, 0.22), donde="estación de meseros y mesas servidas", max_tris=360, v=2)
def jarra_agua(o):
    def pico(P, N):
        s = np.clip((P[:, 2] - 0.178) / 0.042, 0, 1) ** 2
        a = np.arctan2(P[:, 1], P[:, 0])
        k = np.clip(-np.cos(a), 0, 1) ** 6 * s
        return P + np.column_stack([-0.017 * k, P[:, 1] * -0.35 * k, 0.004 * k]), N
    with retoca(o, "cristal", pico):
        _cristal(o, [(4.4, 0), (4.95, 0.4), (5.6, 3.2), (5.95, 8.0), (5.6, 13.0), (5.1, 17.0), (5.25, 20.0), (5.6, 21.6)], [(0, 1.3), (4.4, 1.4), (5.3, 3.4), (5.68, 8.0), (5.34, 13.0), (4.85, 17.0), (5.0, 20.0), (5.36, 21.6)], n=13, nf=34)
    _asa(o, 0.054, 0.052, 0.178, "cristal", vuelo=0.046, r=0.0052, n=6)
    o.revolucion([(0.0484, 0.170), (0, 0.170)], "cristal", lados(o, 13, 34))              # el agua: se ve su espejo
    _hielos(o, 5, 0.044, 0.132, 0.024)
    for i, (x, y, z, c, rx) in enumerate(((0.020, 0.014, 0.146, "limon", 70), (-0.018, 0.022, 0.118, "#f2c40e", 62), (0.006, -0.026, 0.095, "limon", -66))):
        with o.en(x, y, z, rx=rx, rz=20 + 70 * i):
            _rueda(o, 0.024, 0.0035, c)


def _rueda(o, r, g, c, gajos=9):
    """Rueda de cítrico: cáscara, blanco y, de cerca, los gajos."""
    n = lados(o, 8, 27)
    if not o.fino:
        o.revolucion([(r, 0), (r, g), (r * 0.86, g), (0, g)], "comida", n, [c, mezcla(c, "#f3f4dc", 0.4), mezcla(c, "#f8f6d0", 0.6), mezcla(c, "#f8f6d0", 0.45)])
        return
    o.revolucion([(r * 0.985, 0), (r, g * 0.25), (r, g * 0.75), (r * 0.985, g), (r * 0.90, g), (r * 0.86, g), (0, g)], "comida", n, [c, c, c, c, "#f3f4dc", mezcla(c, "#f8f6d0", 0.55), mezcla(c, "#f8f6d0", 0.45)])
    o.revolucion([(0, 0), (r * 0.86, 0), (r * 0.90, 0), (r * 0.985, 0)], "comida", n, [mezcla(c, "#f8f6d0", 0.45), mezcla(c, "#f8f6d0", 0.55), "#f3f4dc", c])
    if o.fino:
        for i in range(gajos):
            a = 2 * PI * i / gajos
            for z, s in ((g + 0.0001, 1), (-0.0001, -1)):
                p = [(0.05 * r * math.cos(a), 0.05 * r * math.sin(a), z), (r * 0.86 * math.cos(a - 0.035), r * 0.86 * math.sin(a - 0.035), z), (r * 0.86 * math.cos(a + 0.035), r * 0.86 * math.sin(a + 0.035), z)]
                o.malla(p, [(0, 1, 2) if s > 0 else (0, 2, 1)], "comida", "#f3f4dc", 8)


@objeto("botella_agua_mesa", "Botella de agua de la casa", "cristalería", medidas=(0.085, 0.085, 0.27), donde="en la mesa, sin gas o con gas", max_tris=220, v=2)
def botella_agua_mesa(o):
    fuera = [(3.3, 0), (4.05, 0.25), (4.25, 1.0, 1), (4.25, 14.6, 1), (3.9, 17.4), (2.6, 20.2), (1.75, 22.0), (1.55, 23.6), (1.55, 25.4), (1.75, 25.6), (1.75, 26.4)]
    dentro = [(0, 1.0), (3.6, 1.0), (3.98, 1.7), (3.98, 14.6), (3.6, 17.3), (2.35, 20.0), (1.5, 21.9), (1.3, 23.6), (1.3, 26.4)]
    n = 16
    _cristal(o, fuera, dentro, n=n, nf=36, d=0.085)
    o.revolucion([(0.0245, 0.2000), (0, 0.2000)], "cristal", lados(o, n, 36))
    o.revolucion(perfil(o, [(0.0190, 0.2525, 1), (0.0190, 0.2680), (0.0180, 0.2698), (0, 0.2700)]), "acero_cepillado", lados(o, 12, 40))
    if o.fino:
        for i in range(24):                                   # moleteado de la tapa
            a = 2 * PI * i / 24
            with o.en(0.0189 * math.cos(a), 0.0189 * math.sin(a), 0.2545, rz=math.degrees(a)):
                o.caja(0.0009, 0.0018, 0.0120, "acero_cepillado")
        gotas(o, [(p[0] / 100, p[1] / 100) for p in fuera], 0.012, 0.215, 70, 2, "cristal")          # recién sacada del frío
    rotulo(o, 0.0425, n, 52, 0.060, 0.128, 90, 96, IMP, ATLAS.uv("et_agua"))


# ── Mantelería ──────────────────────────────────────────────────────────────────────────────────────────
@objeto("servilleta_doblada", "Servilleta de lino doblada en tres", "mantelería", medidas=(0.112, 0.212, 0.011), donde="sobre el plato o a la izquierda de los tenedores", max_tris=90, v=2)
def servilleta_doblada(o):
    cerro = lambda e: [(0.026 + e * x, -0.080 + e * y) for x, y in ((-1.0, 0.0), (-0.35, 0.62), (-0.12, 0.44), (0.22, 0.95), (1.0, 0.0))]
    ola = lambda d: [(0.026 + 0.0088 * t, -0.0825 - d + 0.0009 * math.sin(t * 7.5)) for t in np.linspace(-1.0, 1.0, 7)]
    pano_doblado(o, 0.11, 0.21, 3, 0.0036, "hueso", bies="#d8cdb6", bordado=[("#b99a5c", cerro(0.0088)), ("#5e8f92", ola(0.0)), ("#5e8f92", ola(0.0026))])       # el cerro y el mar de la isla, bordados en una esquina


@objeto("servilleta_rollo", "Servilleta en rollo con aro de latón", "mantelería", medidas=(0.186, 0.066, 0.062), donde="sobre el plato, atravesada", max_tris=290, v=2)
def servilleta_rollo(o):
    # la tela se frunce en el aro y se abre en abanico hacia las dos puntas
    nu, nv = (44, 16) if o.fino else (14, 4)

    def f(u, v):
        t, a = 2 * v - 1, 2 * PI * u
        e = abs(t) ** 1.35
        r = 0.0195 + 0.0105 * e
        pli = 1 + (0.17 * e + 0.02) * math.sin(7 * a + 0.8 * math.sin(2 * a) + 1.2 * t) + 0.07 * e * math.sin(3 * a + 1.0)
        x = 0.090 * t * (1 + 0.035 * math.sin(3 * a + 2 * t) * e)
        return (x, r * pli * math.cos(a), 0.0205 + 0.0095 * e + r * pli * math.sin(a) * (0.86 - 0.12 * e))
    o.rejilla(f, nu, nv, "textil", "lino", voltea=True)
    for s in (-1, 1):                                         # las bocas: la tela se mete hacia adentro en vueltas
        def boca(u, v):
            x, y, z = f(u, 0.5 + 0.5 * s)
            k = 1 - 0.86 * v
            return (x - s * 0.020 * math.sin(PI * min(1, v * 1.2) / 2) + s * 0.004 * math.sin(9 * v + 2 * PI * u), y * k, 0.030 + (z - 0.030) * k)
        o.rejilla(boca, nu, 5 if o.fino else 1, "textil", "#c9bfad", voltea=s < 0)
    with o.en(0, 0, 0.0205, ry=90):
        o.revolucion(perfil(o, [(0.0202, -0.0095, 1), (0.0222, -0.0095), (0.0232, -0.0070), (0.0228, 0.0), (0.0232, 0.0070), (0.0222, 0.0095, 1), (0.0202, 0.0095, 1), (0.0202, -0.0095)] if not o.fino else [(0.0204, -0.0095, 1), (0.0222, -0.0095), (0.0231, -0.0082), (0.0232, -0.0062, 1), (0.0225, -0.0056, 1), (0.0229, -0.0050, 1), (0.0231, 0.0), (0.0229, 0.0050, 1), (0.0225, 0.0056, 1), (0.0232, 0.0062, 1), (0.0231, 0.0082), (0.0222, 0.0095, 1), (0.0204, 0.0095, 1), (0.0204, -0.0095)]), "laton", lados(o, 14, 48))


def _hoja_sola(o, f, nu, nv, g, mat, color_):
    o.rejilla(f, nu, nv, mat, color_)                          # de lejos la tela va sin canto


@objeto("servilleta_piramide", "Servilleta en pirámide", "mantelería", medidas=(0.134, 0.085, 0.118), donde="de pie sobre el plato en cenas formales", max_tris=50, v=2)
def servilleta_piramide(o):
    # tienda de dos caras con la panza de la tela y el canto suave; adentro asoma la segunda hoja
    def cara(s, g=0.0, alto=0.120):
        def f(u, v):
            t = 2 * u - 1
            k = (1 - v) ** 0.92
            panza = 0.010 * math.sin(PI * v) * (1 - abs(t)) * abs(t) * 4
            y = -0.045 + 0.086 * (math.sqrt(t * t + 0.012) - 0.11)
            x = 0.067 * t * (1 + 0.05 * math.sin(PI * v))
            n = math.hypot(1, 1.2)
            return ((x * k + math.copysign(panza, t) / n) * s, (y - 0.004) * k + 0.004 - panza * 0.8 / n + g, (alto - 0.004 * abs(t)) * v + 0.0022 * (1 - v))
        return f
    (tela if o.fino else _hoja_sola)(o, cara(1), round(16 * sobrio() ** 0.5) if o.fino else 6, round(9 * sobrio() ** 0.5) if o.fino else 3, 0.0032, "textil", "blanco")
    (tela if o.fino else _hoja_sola)(o, cara(0.93, 0.0075, 0.106), round(12 * sobrio() ** 0.5) if o.fino else 4, round(7 * sobrio() ** 0.5) if o.fino else 1, 0.0030, "textil", "hueso")
    if o.fino:                                                 # el dobladillo cosido corre por las dos orillas de abajo
        f = cara(1)
        for v in (0.045, 0.062):
            o.tubo([tuple(np.array(f(u, v)) + (0, -0.0017 if abs(2 * u - 1) < 0.2 else -0.0010, 0) + np.array([math.copysign(0.0013, 2 * u - 1), 0, 0])) for u in np.linspace(0.02, 0.98, 25)], 0.00035, "textil", 3, "#d3c7ae", tapas=False)


@objeto("servilleta_usada", "Servilleta usada", "mantelería", medidas=(0.2, 0.175, 0.04), donde="junto al plato al terminar", max_tris=170, v=2)
def servilleta_usada(o):
    # la dejaron pellizcada del centro: los pliegues salen de ahí y se rinden hacia la orilla
    def f(u, v):
        x, y = (u - 0.5) * 2, (v - 0.5) * 2
        a, d = math.atan2(y + 0.12, x - 0.16), min(1.0, math.hypot(x - 0.16, y + 0.12) / 1.25)
        r = 0.5 + 0.5 * math.sin(5 * a + 1.7 * math.sin(2 * a + 0.5) + 1.6 * d)
        orilla = (1 - max(abs(x), abs(y)) ** 5)
        z = 0.0026 + 0.030 * math.exp(-(d / 0.42) ** 2) * (0.55 + 0.45 * r) + 0.021 * r ** 2 * min(1.0, 3 * d) * (1 - d) ** 0.8 + 0.004 * r * orilla
        if o.fino:                                            # tres dobleces largos que se cruzan y se rinden: siempre lisos, como cae el lino
            pl = lambda e, an, h: h * math.exp(-(e / an) ** 2)
            z = 0.0022 + (pl(x + 0.25 * y - 0.12 + 0.10 * math.sin(2.4 * y), 0.20, 0.0245) * (0.80 + 0.20 * math.cos(1.6 * y)) + pl(y - 0.55 * x + 0.42 + 0.08 * math.sin(3 * x), 0.17, 0.0165) * (0.5 + 0.5 * min(1.0, abs(x - 0.1) * 2)) + pl(y + 0.35 * x - 0.55, 0.16, 0.015) * (0.4 + 0.6 * abs(x)) + 0.0045 * (0.5 + 0.5 * math.sin(4.2 * x - 3.1 * y))) * (0.35 + 0.65 * orilla)
        enc = 0.086 + 0.014 * math.sin(2 * a + 0.4)
        return (x * enc + 0.006 * math.sin(3 * y + 1), y * enc * 0.92 + 0.007 * math.sin(2.6 * x), z)
    if o.fino:
        tela(o, f, 34, 32, 0.0012, "textil", "hueso")
        orla = [(0.035 + 0.93 * t, 0.035) for t in np.linspace(0, 1, 18)]
        for k in range(4):                                     # dobladillo
            P = []
            for u, v in orla:
                for _ in range(k):
                    u, v = 1 - v, u
                x, y, z = f(u, v); P.append((x, y, z + 0.0008))
            o.tubo(P, 0.00045, "textil", 3, "#d8cdb6", tapas=False)
    else:
        o.rejilla(f, 9, 8, "textil", "hueso", suave=120)


@objeto("servilleta_coctel", "Servilleta de coctel", "mantelería", medidas=(0.12, 0.12, 0.002), donde="debajo de cada trago en la barra", max_tris=40, v=2)
def servilleta_coctel(o):
    if not o.fino:
        o.caja(0.12, 0.12, 0.0016, "papel", color_="#f6f3ea")
        return
    for k in range(3):                                        # papel gofrado doblado en cuatro: las hojas no casan exactas
        with o.en(0.0005 * k, -0.0004 * k, 0.0002 + 0.0005 * k, rz=0.5 * (k - 1)):
            tela(o, lambda u, v, k=k: ((u - 0.5) * 0.1185, (v - 0.5) * 0.1185, 0.0002 + 0.0006 * (abs(2 * u - 1) ** 6 + abs(2 * v - 1) ** 6) * k / 4), 8, 8, 0.00025, "papel", "#f6f3ea")
    for s in (-1, 1):
        for e in (0, 90):
            with o.en(0.001, -0.0008, 0.00165, rz=e + 0.5):
                with o.en(0, s * 0.051, 0):
                    o.lamina(0.106, 0.0016, "papel", "#ded6c2")
    with o.en(0.030, -0.030, 0.0018):                          # el cerro de la casa, impreso en la esquina
        o.malla([(-0.010, 0, 0), (-0.0035, 0.0062, 0), (-0.0012, 0.0044, 0), (0.0022, 0.0095, 0), (0.010, 0, 0)], [(0, 2, 1), (0, 4, 2), (2, 4, 3)], "papel", "#b59a63", 180)
        for d in (0.0022, 0.0040):
            with o.en(0, -d, 0):
                o.lamina(0.020, 0.0008, "papel", "#6d9698")


@objeto("mantel_redondo", "Mantel redondo de lino", "mantelería", medidas=(1.34, 1.34, 0.323), donde="mesas redondas (va sobre la cubierta)", max_tris=370, v=2)
def mantel_redondo(o):
    nu, zs = (150, (0.0, 0.03, 0.09, 0.22, 0.50, 0.94, 0.955, 1.0)) if o.fino else (36, (0.0, 0.10, 1.0))
    P, T = [(0, 0, 0.323)], []

    def onda(a):                                              # los dobleces de una tela redonda: picos angostos, valles anchos, ninguno igual
        b = 11 * a + 0.55 * math.sin(2 * a + 0.4) + 0.30 * math.sin(5 * a)
        return (0.5 + 0.5 * math.cos(b)) ** 1.5 * (0.86 + 0.14 * math.sin(3 * a + 1))
    aros = [(0.30, None), (0.565, None), (0.592, 0.0)] + [(None, t) for t in zs[1:]]
    for r, t in aros:
        for i in range(nu):
            a = 2 * PI * i / nu
            if t is None or t == 0.0:
                P.append((r * math.cos(a), r * math.sin(a), 0.323 if t is None else 0.3205))
            else:
                q = 0.600 - 0.022 * t ** 0.7 + 0.094 * onda(a) * t ** 0.75
                P.append((q * math.cos(a), q * math.sin(a), 0.3205 * (1 - t) + 0.006 * t * onda(a) + 0.001 - 0.010 * min(1.0, t * 12) * (1 - t)))
    for i in range(nu):
        j = (i + 1) % nu
        T.append((0, 1 + i, 1 + j))
        for r in range(len(aros) - 1):
            a, b, c, d = 1 + r * nu + i, 1 + r * nu + j, 1 + (r + 1) * nu + j, 1 + (r + 1) * nu + i
            T += [(a, d, c), (a, c, b)]
    C = "blanco"
    if o.fino:                                                 # el dobladillo ancho, con su costura
        C = np.tile(lib.color("blanco"), (len(P), 1)); C[-2 * nu - nu:-nu] *= 0.90
    o.malla(P, T, "textil", C, 180)


@objeto("camino_mesa", "Camino de mesa", "mantelería", medidas=(0.36, 1.83, 0.004), donde="al centro de mesas largas de madera", max_tris=50, v=2)
def camino_mesa(o):
    nu, nv = (14, 56) if o.fino else (1, 3)

    def f(u, v):
        x, y = (u - 0.5) * 0.36, (v - 0.5) * 1.78
        q = 0.0009 * (math.sin(y * 21 + x * 9) + 0.7 * math.sin(y * 34 - x * 22 + 1)) if o.fino else 0.0
        return (x + 0.0016 * math.sin(y * 7), y, 0.0014 + max(0.0, q))
    tela(o, f, nu, nv, 0.0022, "textil", "#b9a888")
    for s in (-1, 1):
        if o.fino:                                             # franjas tejidas: siguen la misma onda del camino
            for y0, an, tinte in ((0.845, 0.010, "turquesa"), (0.8285, 0.0028, "turquesa"), (0.8615, 0.0028, "turquesa"), (0.8180, 0.0016, "#8a7a5c")):
                def franja(u, v, y0=y0, an=an):
                    x, y, z = f(u, (s * y0 + (v - 0.5) * an) / 1.78 + 0.5)
                    return x, y, z + 0.00155
                o.rejilla(franja, 14, 1, "textil", tinte)
        else:
            with o.en(0, s * 0.845, 0.0026):
                o.lamina(0.358, 0.010, "textil", "turquesa")
                with o.en(0, -s * 0.017, 0):
                    o.lamina(0.358, 0.003, "textil", "turquesa")
        m = 44 if o.fino else 1                               # fleco anudado
        for i in range(m):
            x = (i + 0.5) / m * 0.352 - 0.176
            q = 0.0032 * math.sin(i * 2.7)
            if o.fino:
                o.tubo([(x, s * 0.889, 0.0016), (x + q * 0.4, s * 0.900, 0.0012), (x + q, s * 0.9145, 0.0008)], [0.0011, 0.0009, 0.0013], "textil", 3, "#c9b999", tapas=False)
            else:
                with o.en(0, s * 0.902, 0.0008):
                    o.lamina(0.35, 0.026, "textil", "#c9b999")


@objeto("mantel_individual", "Mantel individual de fibra", "mantelería", medidas=(0.38, 0.38, 0.005), donde="mesas sin mantel: terrazas y bar de playa", max_tris=160, v=2)
def mantel_individual(o):
    if not o.fino:
        o.revolucion([(0.19, 0), (0.19, 0.0030), (0.1865, 0.0045), (0.10, 0.0040), (0, 0.0042)], "mimbre", 20, ["#a8895c", "#b39464", "#c2a878", "#c6ad7e", "#b99d6c"])
        return
    v = 15                                                    # cordón cosido en caracol, vuelta por vuelta
    pf, cs = [(0.19, 0.0)], ["#a8895c"]
    for i in range(v):
        r = 0.19 * (1 - i / v)
        c = mezcla("#c2a878", "#ae9060", 0.5 + 0.5 * math.sin(i * 2.1))
        pf += [(r - 0.0004, 0.0030), (r - 0.19 / v * 0.5, 0.0048), (r - 0.19 / v + 0.0004, 0.0026)]
        cs += [mezcla(c, "#7a5c34", 0.55), c, mezcla(c, "#7a5c34", 0.55)]
    pf[-1] = (0.0, 0.0044)
    o.revolucion(pf, "mimbre", 48 / lib.FINO, cs, suave=140)


@objeto("mantel_individual_cuero", "Mantel individual de cuero", "mantelería", medidas=(0.44, 0.32, 0.0035), donde="barras y mesas de madera", max_tris=70, v=2)
def mantel_individual_cuero(o):
    o.extrusion(rect_redondo(0.44, 0.32, 0.02, 6 if o.fino else 2), 0.0030, "cuero", "#5a3a26", bisel=0.0008)
    _pespunte(o, 0.44 - 0.014, 0.32 - 0.014, 0.0031, "#c9a878")


def _pespunte(o, w, h, z, color_, paso=0.0075, r=0.0004, mat="cuero"):
    """Costura de cerca: puntada por puntada alrededor de un rectángulo."""
    if not o.fino:
        return
    for lx, ly, dx, dy in ((-w / 2, -h / 2, 1, 0), (w / 2, -h / 2, 0, 1), (w / 2, h / 2, -1, 0), (-w / 2, h / 2, 0, -1)):
        L = w if dx else h
        n = int(L / paso)
        for i in range(n):
            t = (i + 0.5) * L / n
            with o.en(lx + dx * t, ly + dy * t, z, rz=90 if dy else 0):
                o.malla([(-paso * 0.33, -r, 0), (paso * 0.33, -r, 0), (paso * 0.33, r, 0), (-paso * 0.33, r, 0), (0, 0, r * 1.3)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], mat, color_, 180)


@objeto("portavasos", "Portavasos de la casa", "mantelería", medidas=(0.095, 0.095, 0.004), donde="debajo de cada trago", max_tris=60, v=2)
def portavasos(o):
    o.extrusion(circulo(0.0475, 48 if o.fino else 16), 0.0038, IMP, bisel=0.0006 if o.fino else 0.0, uv=ATLAS.uv("posavasos"))
    if o.fino:                                                 # cartón de dos hojas: la de abajo es kraft y se asoma en el canto
        a, b, d, e = ATLAS.uv("et_tequila_reposado")
        pf = [(0.0462, 0.0001), (0.0472, 0.0003), (0.0478, 0.0008), (0.0478, 0.0016), (0.0474, 0.0019)]
        o.rejilla(lambda u, v: (pf[round(v * 4)][0] * math.cos(2 * PI * u), pf[round(v * 4)][0] * math.sin(2 * PI * u), pf[round(v * 4)][1]), 60, 4, IMP, uv=(a + (d - a) * 0.015, b + (e - b) * 0.30, a + (d - a) * 0.03, b + (e - b) * 0.70))


# ── Centro de mesa ──────────────────────────────────────────────────────────────────────────────────────
def _llama(o, z, alto=0.022):
    """La flama: gota angosta que se ladea apenas."""
    pf = [(0.0, z), (0.0026, z + alto * 0.10), (0.0040, z + alto * 0.28), (0.0033, z + alto * 0.52), (0.0016, z + alto * 0.78), (0.0, z + alto)] if o.fino else [(0.0, z), (0.0041, z + alto * 0.28), (0.0028, z + alto * 0.62), (0.0, z + alto)]
    o.revolucion(pf, "luz_vela", 6, suave=180)


def _vela(o, r, alto, color_="#f3ead6", llama=True):
    """Vela encendida un rato: la orilla redondeada, el charco de cera hundido y el pabilo doblado."""
    c, dentro = color_, mezcla(color_, "#fff3d6", 0.5)
    pf = [(r, 0), (r, alto - 0.0035), (r - 0.0012, alto - 0.0008), (r * 0.84, alto), (r * 0.66, alto - 0.0028), (r * 0.40, alto - 0.0048), (0, alto - 0.0052)]
    if not o.fino:
        pf = [pf[0], pf[1], pf[3], pf[5], pf[6]]
    if o.fino:                                                 # la cera se enciende por dentro cerca de la flama y se apaga hacia abajo
        h, tibio = max(0.004, alto - 0.024), mezcla(color_, "#ffd9a0", 0.55)
        pf = [pf[0], (r, h * 0.6), (r, h)] + pf[1:]
        o.revolucion(pf, "cera", min(14, 10 + r * 120), [c, c, mezcla(c, tibio, 0.18), mezcla(c, tibio, 0.75), tibio, tibio, mezcla(tibio, "#fff0cc", 0.4), "#ffeec8", "#fff0d0"])
    else:
        o.revolucion(pf, "cera", 10, [c] * (len(pf) - 3) + [mezcla(c, dentro, 0.5), dentro, dentro])
    if o.fino:
        o.tubo([(0, 0, alto - 0.0058), (0, 0, alto - 0.0020), (0.0004, 0.0002, alto + 0.0016), (0.0013, 0.0004, alto + 0.0036)], [0.0007, 0.0007, 0.0006, 0.0004], "mate", 4, "negro")
        for g, l in ((40, 0.42), (200, 0.26)):                # dos lágrimas de cera
            a = math.radians(g + r * 9000)
            h = min(alto * l, 0.045)
            with o.en((r + 0.0001) * math.cos(a), (r + 0.0001) * math.sin(a), 0, rz=math.degrees(a)):
                o.rejilla(lambda u, v, h=h: (0.0011 * math.sin(PI * u) * (0.45 + 0.55 * v ** 3) * math.sin(PI * min(1, 0.12 + 0.88 * v)) ** 0.5, (u - 0.5) * 2 * r * (0.10 + 0.05 * v ** 4) * math.sin(PI * min(1, 0.10 + 0.86 * v)) ** 0.5, alto - 0.0015 - h * v), 4, 7, "cera", c, voltea=True)
    else:
        with o.en(0, 0, alto - 0.006):
            o.cilindro(0.0008, 0.008, "mate", 4, "negro", tapa=False)
    if llama:
        _llama(o, alto - 0.001)


@objeto("vela_fanal", "Vela en fanal de cristal", "centro de mesa", medidas=(0.1, 0.1, 0.16), donde="al centro de cada mesa", max_tris=280, v=2)
def vela_fanal(o):
    o.revolucion(perfil(o, [(0.0415, 0, 1), (0.0455, 0.0012), (0.0462, 0.0040), (0.0448, 0.0066, 1), (0.0425, 0.0090), (0.0418, 0.0125, 1), (0, 0.0125)]), "laton", lados(o, 14, 40))
    fuera = [(3.95, 1.15), (4.45, 3.2), (4.95, 7.0), (4.88, 10.2), (4.35, 13.4), (4.0, 16.0)]
    _cristal(o, fuera, [(4.0, 1.2), (4.27, 3.2), (4.77, 7.0), (4.70, 10.2), (4.17, 13.4), (3.82, 16.0)], n=15, nf=36, alto=0.16)
    with o.en(0, 0, 0.0125):
        _vela(o, 0.0255, 0.072)


@objeto("vela_votiva", "Vela votiva en vasito", "centro de mesa", medidas=(0.06, 0.06, 0.065), donde="mesas chicas, barras y repisas", max_tris=240, v=2)
def vela_votiva(o):
    pf = [(0.0215, 0, 1), (0.0245, 0.0012), (0.0262, 0.0060), (0.0282, 0.0300), (0.0300, 0.0635, 1), (0.0292, 0.0650), (0.0280, 0.0635, 1), (0.0262, 0.0300), (0.0232, 0.0072), (0, 0.0055)]
    if o.fino:
        facetado(o, perfil(o, pf), 12, 0.006, 0.046, "vidrio_color", "#d8a24a")
    else:
        o.revolucion(perfil(o, pf), "vidrio_color", lados(o, 12, 56), "#d8a24a")
    with o.en(0, 0, 0.0055):
        _vela(o, 0.0205, 0.024)


@objeto("candelabro", "Candelabro de latón con vela larga", "centro de mesa", medidas=(0.09, 0.09, 0.32), donde="mesas de gala y consolas", max_tris=370, v=2)
def candelabro(o):
    o.revolucion(perfil(o, [(0.0435, 0, 1), (0.0450, 0.0012), (0.0445, 0.0036, 1), (0.0330, 0.0056), (0.0160, 0.0105), (0.0085, 0.0190), (0.0062, 0.0300), (0.0068, 0.0400, 1), (0.0098, 0.0430), (0.0098, 0.0470), (0.0068, 0.0500, 1), (0.0056, 0.0620), (0.0066, 0.0740), (0.0130, 0.0810), (0.0205, 0.0835, 1), (0.0208, 0.0850), (0.0190, 0.0862, 1), (0.0138, 0.0868, 1), (0.0130, 0.0960), (0.0138, 0.1020, 1), (0.0112, 0.1020, 1), (0.0112, 0.0920, 1), (0, 0.0920)], normal=0.0016), "laton", lados(o, 12, 46))
    with o.en(0, 0, 0.092):
        _vela(o, 0.0105, 0.20, "#f6f1e2")


def _hoja(o, largo, ancho, cae=0.5, color_="hoja", torce=0.0):
    """Hoja que nace en el origen y crece hacia +Y: nervadura hundida, orilla ondulada y punta que cae."""
    a, b = lib.color(color_), lib.color("#8fb866")
    nu, nv = (4, 9) if o.fino else (2, 2)

    def f(u, v):
        x, w = 2 * u - 1, ancho / 2 * math.sin(PI * min(1.0, 0.04 + 0.96 * v) ** 0.85) ** 0.85
        z = largo * (0.42 * v - cae * v * v) + 0.30 * w * abs(x) ** 1.3 + (0.05 * w * math.sin(v * 21) * abs(x) if o.fino else 0)
        return (x * w + torce * largo * v * v, largo * v * (1 - 0.10 * v), z)
    o.rejilla(f, nu, nv, "mate", lambda P: np.array([mezcla(a, b, 0.42 if abs(p[0] - torce * p[1] ** 2 / max(largo, 1e-6)) < ancho * 0.03 and o.fino else 0.10 * math.sin(p[1] * 90) ** 2) for p in P]))


@objeto("florero_mesa", "Florerito con flores de la isla", "centro de mesa", medidas=(0.130, 0.128, 0.212), donde="centro de mesa", max_tris=500, v=2)
def florero_mesa(o):
    fuera = [(0.0190, 0, 1), (0.0250, 0.0014), (0.0320, 0.0120), (0.0345, 0.0330), (0.0290, 0.0600), (0.0180, 0.0820), (0.0165, 0.0915), (0.0200, 0.1000, 1)]
    dentro = [(0.0188, 0.1004, 1), (0.0174, 0.0990, 1), (0.0142, 0.0910), (0.0156, 0.0815), (0.0265, 0.0590), (0.0320, 0.0330), (0.0295, 0.0130), (0, 0.0070)]
    o.revolucion(perfil(o, fuera + dentro if o.fino else fuera), "vidrio_color", lados(o, 13, 36), "#bcd9d4")
    if o.fino:                                                 # el agua, a media panza
        o.revolucion([(0.0296, 0.0540), (0, 0.0540)], "vidrio_color", lados(o, 13, 36), "#cfe4e0")
    tallos = ((0, 18, 0.205, "#fdf7ec", "#f6d9a8", 0.031), (128, 26, 0.172, "#f6a9c4", "#e2437c", 0.029), (242, 23, 0.188, "#fdf7ec", "#f6d9a8", 0.028))
    for i, (a, incl, largo, c1, c0, r) in enumerate(tallos):
        corre = 0.078 * math.tan(math.radians(incl)) - 0.0118  # se cruzan adentro y salen por la boca sin atravesar el vidrio
        with o.en(corre * math.sin(math.radians(a)), -corre * math.cos(math.radians(a)), 0.014, rz=a, rx=-incl):
            L = largo - 0.012
            o.tubo([(0, 0, 0), (0, 0.003, L * 0.35), (0, 0.004, L * 0.7), (0, 0, L)] if o.fino else [(0, 0, 0.05), (0, 0.003, L * 0.6), (0, 0, L)], [0.0015, 0.0014, 0.0013, 0.0020] if o.fino else 0.0015, "mate", seg=5 if o.fino else 3, color_="#5f8f3c", tapas=False)
            with o.en(0, 0, L - 0.001, rx=8):
                if o.fino:                                    # cáliz
                    o.revolucion([(0.0012, -0.005), (0.0038, -0.001), (0.0046, 0.002)], "mate", 8 / lib.FINO, "#6f9a48")
                flor(o, r, c0, c1, sem=i, mat="mate", petalos=(5, 5) if i != 1 else (6, 5, 4))
            for j in range(2 if o.fino else 1):
                with o.en(0, 0.002, L * (0.62 + 0.14 * j), rz=70 + 150 * j + 40 * i, rx=22):
                    _hoja(o, 0.052 - 0.008 * j, 0.020, 0.45, "hoja", 0.12)


@objeto("salero", "Salero de porcelana", "centro de mesa", medidas=(0.04, 0.04, 0.075), donde="centro de mesa", max_tris=130, v=2)
def salero(o):
    n = lados(o, 12, 46)
    o.revolucion(perfil(o, [(0.0165, 0, 1), (0.0190, 0.0012), (0.0200, 0.0080), (0.0190, 0.0300), (0.0150, 0.0520), (0.0126, 0.0600, 1)], 0.00006), "porcelana", lados(o, 12, 60))
    if o.fino:                                                # tapón de rosca: filete, cuello y domo sin aristas
        o.revolucion(perfil(o, [(0.0126, 0.0592, 1), (0.0134, 0.0596), (0.0134, 0.0612), (0.0129, 0.0617, 1), (0.0130, 0.0660), (0.0126, 0.0690), (0.0112, 0.0718), (0.0078, 0.0741), (0.0040, 0.0749), (0, 0.0750)], 0.00006), "acero_pulido", n)
    else:
        o.revolucion(perfil(o, [(0.0130, 0.0590, 1), (0.0130, 0.0672, 1), (0.0118, 0.0710), (0.0072, 0.0742), (0, 0.0750)]), "acero_pulido", n)
    if o.fino:                                                # los agujeros de la sal y el filete del tapón
        for i in range(7):
            r, a = (0.0052, i * PI / 3) if i else (0.0, 0.0)
            with o.en(r * math.cos(a), r * math.sin(a), 0.0751 if not i else 0.07470):
                o.revolucion([(0.0007, 0), (0, 0.0001)], "porcelana", 8 / lib.FINO, "#141414")


@objeto("pimentero", "Molinillo de pimienta", "centro de mesa", medidas=(0.05, 0.05, 0.16), donde="centro de mesa", max_tris=210, v=2)
def pimentero(o):
    n = lados(o, 12, 44)
    with retoca(o, "madera_obj", veta=True):
        o.revolucion(perfil(o, [(0.0225, 0, 1), (0.0250, 0.0016), (0.0246, 0.0100), (0.0195, 0.0330), (0.0158, 0.0620), (0.0172, 0.0860), (0.0212, 0.1040), (0.0206, 0.1130, 1)], 0.00009), "madera_obj", n, "nogal")
        o.revolucion(perfil(o, [(0.0200, 0.1160, 1), (0.0216, 0.1210), (0.0208, 0.1330), (0.0140, 0.1460), (0.0086, 0.1490, 1), (0, 0.1490)], 0.00009), "madera_obj", n, "nogal")
    o.revolucion([(0.0204, 0.1128, 1)[:2], (0.0209, 0.1133), (0.0209, 0.1141), (0.0202, 0.1144), (0.0202, 0.1149), (0.0209, 0.1152), (0.0209, 0.1159), (0.0200, 0.1163)] if o.fino else [(0.0200, 0.1130), (0.0200, 0.1160)], "acero_pulido", n)                 # la junta donde gira
    o.revolucion(perfil(o, [(0.0040, 0.1488, 1), (0.0040, 0.1510), (0.0072, 0.1530), (0.0072, 0.1580), (0.0050, 0.1600), (0, 0.1600)], normal=0.0009), "acero_pulido", lados(o, 8, 24))


@objeto("aceitera", "Aceitera y vinagrera", "centro de mesa", medidas=(0.156, 0.072, 0.2), donde="mesas con pan y ensaladas", max_tris=490, v=2)
def aceitera(o):
    o.extrusion(rect_redondo(0.156, 0.072, 0.034, 8 if o.fino else 3), 0.010, "madera_obj", "nogal", bisel=0.0016)
    n, nf = 11, 30
    for s, c in ((-1, "#c0a52c"), (1, "#4a1810")):
        with o.en(s * 0.038, 0, 0.0085):
            fuera = [(2.2, 0), (2.6, 0.25), (2.75, 1.0), (2.75, 7.6), (2.35, 10.0), (1.25, 12.4), (0.95, 14.0), (0.95, 15.4), (1.15, 15.6), (1.15, 16.2)]
            dentro = [(0, 0.7), (2.2, 0.75), (2.52, 1.2), (2.52, 7.6), (2.12, 9.9), (1.02, 12.3), (0.75, 14.0), (0.75, 16.2)]
            _cristal(o, fuera, dentro, n=n, nf=nf)
            _liquido(o, [(0.0215, 0.0078), (0.0250, 0.0120), (0.0250, 0.0760), (0.0210, 0.0990), (0.0100, 0.1230)], c, 0.56 if s < 0 else 0.66, lados(o, n, nf), mete=0.0004)
            o.revolucion(perfil(o, [(0.0100, 0.1600, 1), (0.0092, 0.1650), (0.0050, 0.1690)]) if not o.fino else perfil(o, [(0.0108, 0.1600, 1), (0.0118, 0.1606), (0.0118, 0.1622), (0.0106, 0.1632), (0.0080, 0.1650), (0.0054, 0.1680), (0.0046, 0.1700, 1)], 0.00008), "acero_pulido", lados(o, 8, 34))
            if o.fino:                                         # vertedor doblado, con su boca cortada en bisel
                canuto(o, [(0, 0, 0.166), (0, 0, 0.175), (0, -0.0030, 0.1810), (0, -0.0092, 0.1862), (0, -0.0165, 0.1905)], [0.0046, 0.0041, 0.0037, 0.0032, 0.0028], "acero_pulido", 7, n=4)
                continue
            o.tubo([(0, 0, 0.166), (0, 0, 0.178), (0, -0.0165, 0.1905)], [0.0046, 0.0038, 0.0027], "acero_pulido", 6)


@objeto("numero_mesa", "Número de mesa", "centro de mesa", medidas=(0.066, 0.04, 0.125), donde="centro de mesa, viendo hacia el pasillo", max_tris=90, v=2)
def numero_mesa(o, n=7):
    o.revolucion(perfil(o, [(0.0190, 0, 1), (0.0200, 0.0010), (0.0196, 0.0056), (0.0180, 0.0066, 1), (0.0030, 0.0072)]), "laton", lados(o, 12, 48))
    if o.fino:                                                 # poste torneado: roseta abajo y, arriba, la mordaza que abraza el marco
        o.revolucion([(0.0052, 0.0070), (0.0052, 0.0082), (0.0036, 0.0098), (0.0021, 0.0106), (0.0019, 0.0130), (0.0019, 0.0385), (0.0030, 0.0392), (0.0030, 0.0412), (0.0019, 0.0420), (0.0019, 0.0430)], "laton", 18 / lib.FINO)
        with o.en(0, 0, 0.0405):
            o.caja(0.0110, 0.0040, 0.0060, "laton", r=0.0008)
        o.revolucion([(0.0176, 0.0067), (0.0168, 0.0073), (0.0160, 0.0068)], "laton", 48 / lib.FINO)
    else:
        o.cilindro(0.0019, 0.043, "laton", 5, tapa=False)
    with o.en(0, 0, 0.0835, rx=90):
        for s in (0, 180):
            with o.en(0, 0, 0, ry=s), o.en(0, 0, 0.0007):
                o.lamina(0.064, 0.08, IMP, uv=ATLAS.uv(f"numero_{n}"))
        with o.en(0, 0, -0.0006):
            o.caja(0.0655, 0.0815, 0.0012, "laton")


@objeto("letrero_reservado", "Letrero de reservado", "centro de mesa", medidas=(0.13, 0.043, 0.064), donde="mesas apartadas", max_tris=50, v=2)
def letrero_reservado(o):
    # una sola lámina doblada en tienda, con el doblez redondo
    g, h, r = 17, 0.0640, 0.0022
    c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
    y0, z0 = h * s, 0.0008
    lomo = [(r * math.cos(math.radians(a)), h * c - r + r * math.sin(math.radians(a)) + 0.0012) for a in (range(10, 171, 20) if o.fino else (20, 90, 160))]
    o.cinta([(y0, z0)] + lomo + [(-y0, z0)], 0.13, 0.0013, "satinado", "#1b2d33", suave=70)
    for e in (0, 180):
        with o.en(rz=e), o.en(0, -(y0 + r) / 2 - 0.0012, h * c / 2 + 0.0002, rx=90 - math.degrees(math.atan2(y0 - r, h * c - r))):
            o.lamina(0.126, 0.0585, IMP, uv=ATLAS.uv("reservado"))


@objeto("carta", "Carta del restaurante", "centro de mesa", medidas=(0.21, 0.31, 0.010), donde="sobre el plato o en la estación de meseros", max_tris=150, v=2)
def carta(o):
    c = "#1b2d33"
    o.caja(0.21, 0.31, 0.0024, "cuero", color_=c, r=0.0009)
    with o.en(0.0015, 0, 0.0024):
        o.caja(0.2015, 0.302, 0.0044, "papel", color_="#efe6d0")
    with o.en(0, 0, 0.0068):
        o.caja(0.21, 0.31, 0.0026, "cuero", color_=c, r=0.0010)
        with o.en(0, 0, 0.0031):
            o.lamina(0.196, 0.294, IMP, uv=ATLAS.uv("carta_portada"))
        _pespunte(o, 0.203, 0.303, 0.0027, "#b8975a")
    o.tubo([(-0.1035, -0.155, 0.0048), (-0.1035, 0.155, 0.0048)], 0.0046, "cuero", seg=6, color_=c)   # el lomo


@objeto("carta_abierta", "Carta abierta", "centro de mesa", medidas=(0.425, 0.31, 0.024), donde="en manos del comensal o sobre la mesa", max_tris=140, v=2)
def carta_abierta(o):
    m = 10 if o.fino else 3
    for s, c in ((-1, "carta_dentro"), (1, "carta_vinos")):
        def hoja(u, z, s=s):                                  # abre desde el lomo, sube en curva y se acuesta
            x = u * 0.2085
            return s * x, z + 0.0185 * math.sin(PI * min(1.0, u * 1.05) ** 0.62) * (1 - 0.45 * u) + 0.0012
        for z0, g, al, mat, cl in ((0.0, 0.0024, 0.31, "cuero", "#1b2d33"), (0.0022, 0.0014, 0.302, "papel", "#efe6d0")):
            with o.en(rz=90):
                o.cinta([(-hoja(i / m, z0)[0], hoja(i / m, z0)[1]) for i in range(m + 1)], al, g, mat, cl)
        u0, v0, u1, v1 = ATLAS.uv(c)
        P, UV, T = [], [], []
        for i in range(m + 1):
            u = 0.02 + 0.96 * i / m
            x, z = hoja(u, 0.0022)
            for e in (-1, 1):
                P.append((x, e * 0.149, z + 0.00115)); f = u if s > 0 else 1 - u
                UV.append((u0 + (u1 - u0) * f, v1 if e < 0 else v0))
        for i in range(m):
            q = (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1)
            T += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if s > 0 else [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
        o.malla(P, T, IMP, None, 180, UV)


@objeto("portacuentas", "Portacuentas de cuero con la cuenta", "centro de mesa", medidas=(0.13, 0.24, 0.017), donde="al final, junto a quien paga", max_tris=230, v=2)
def portacuentas(o):
    c = "#2a1c14"
    o.caja(0.13, 0.24, 0.0034, "cuero", color_=c, r=0.0012)
    with o.en(0.002, 0.010, 0.0036, rz=-1.5):                 # la nota asoma por arriba de la tapa entreabierta
        o.lamina(0.085, 0.198, IMP, uv=ATLAS.uv("cuenta"), nx=1, ny=8 if o.fino else 2, f=lambda x, y: 0.0004 + 0.0028 * max(0.0, y / 0.099) ** 2)
    with o.en(0, -0.074, 0.0036):                             # solapa de abajo que la detiene
        o.caja(0.13, 0.092, 0.0020, "cuero", color_="#33231a", r=0.0008)
        _pespunte(o, 0.122, 0.084, 0.0021, "#b8975a")
    with o.en(0.036, -0.020, 0.0058, rz=9):                   # la pluma
        o.tubo([(0, -0.066, 0.0046), (0, -0.064, 0.0046), (0, 0.004, 0.0046)], [0.0036, 0.0046, 0.0046], "brillo", seg=7, color_="#101820")
        o.tubo([(0, 0.004, 0.0046), (0, 0.007, 0.0046)], 0.0048, "brillo", seg=7, color_="#c9a35c", tapas=False)
        o.tubo([(0, 0.007, 0.0046), (0, 0.050, 0.0046), (0, 0.062, 0.0046), (0, 0.069, 0.0046)], [0.0044, 0.0042, 0.0026, 0.0005], "brillo", seg=7, color_="#101820")
        if o.fino:
            with o.en(0, -0.038, 0.0094):
                o.caja(0.0022, 0.040, 0.0008, "brillo", color_="#c9a35c", r=0.0003)


@objeto("mentas", "Platito de mentas", "centro de mesa", medidas=(0.08, 0.08, 0.014), donde="con la cuenta", max_tris=160, v=2)
def mentas(o):
    o.revolucion(perfil(o, [(0.0240, 0, 1), (0.0252, 0.0008), (0.0290, 0.0040), (0.0385, 0.0098), (0.0400, 0.0112, 1), (0.0392, 0.0118), (0.0370, 0.0108, 1), (0.0285, 0.0058), (0.0230, 0.0034), (0, 0.0030)], normal=0.0008), "plata", lados(o, 14, 52))
    for i in range(6):                                        # almohaditas de menta, unas verdes y otras blancas
        a, r = i * 1.26, 0.0135 if i < 5 else 0.0
        with o.en(r * math.cos(a), r * math.sin(a), 0.0034 if i < 5 else 0.0060, rz=i * 53, rx=6 * (i % 3 - 1)):
            if o.fino:
                o.mullido(0.0145, 0.0125, 0.0062, "comida", ("#f6f5f0", "#bfe3d0")[i % 2], r=0.0030, n=(4, 4, 2), infla=0.0013)
            else:
                o.caja(0.0145, 0.0125, 0.0062, "comida", color_=("#f6f5f0", "#bfe3d0")[i % 2])


con_matiz(__name__)
