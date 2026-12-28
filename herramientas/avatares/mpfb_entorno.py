# RLR · Isla La Encantada — Ricardo López Reyero
"""Arranca MPFB 2 dentro de `bpy` (Blender como módulo) para usarlo como HERRAMIENTA DE CONSTRUCCIÓN.

MPFB es GPLv3: aquí sólo se ejecuta para fabricar modelos; ningún archivo suyo se copia a `web/`.
Lo que sale (mallas, texturas, esqueletos) es CC0 según la licencia de MakeHuman/MPFB.

Variables de entorno:
  BLENDER_USER_RESOURCES  carpeta de usuario de Blender con `extensions/user_default/mpfb`
                          (enlace a `<mpfb2>/src/mpfb`)
  AVATARES_MHDATA         assets de MakeHuman ya preparados con `prepara_assets.py`
"""
import importlib
import os

import addon_utils
import bpy

_RLR = "Ricardo López Reyero"
MODULO = "bl_ext.user_default.mpfb"
MHDATA = os.environ.get("AVATARES_MHDATA", "")


def arranca():
    """Activa MPFB (sin red: `bpy.app.online_access` queda apagado) y devuelve sus servicios."""
    if MODULO not in bpy.context.preferences.addons:
        addon_utils.enable(MODULO, default_set=True)
    return importlib.import_module(MODULO + ".services")


def asset(*partes):
    p = os.path.join(MHDATA, *partes)
    if not os.path.exists(p):
        raise FileNotFoundError(p)
    return p


def limpia_escena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable(MODULO, default_set=True)
