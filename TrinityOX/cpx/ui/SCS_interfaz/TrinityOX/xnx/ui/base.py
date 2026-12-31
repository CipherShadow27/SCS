"""XNX: imports y permisos."""
# CORRECCIONES-PERSONALIDAD-IA-V5 pantalla con personalidad
# XNX-CPX-4-SECCIONES-V1 pantalla XentinelX 4 secciones
"""
BIGSHADOW LABS | Shadow Core Security
CypherX Engine 0.1.0-beta "Genesis"
Author: CypherWolf

@Module: xnx.py
@Description: Pantalla de XentinelX (XEN) con terminal embebida.
    Copia este archivo a TrinityOX/xnx/ui/pantalla.py, reemplazando el
    esqueleto vacío. El dashboard lo importa como XentinelXFrame
    (y también como XNXFrame, por compatibilidad).

    La terminal corre dentro de la misma ventana, sin abrir
    otra ventana. Los scripts corren en un hilo aparte para
    que la interfaz no se congele.
"""

import os
import queue
import subprocess
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path

try:
    from core.registro.scripts_fase1 import scripts_para as _scripts_fase1
    from core.registro.scripts_fase1 import TIMEOUT_SEG as _TIMEOUT_SEG
    _FALLA_REGISTRO = None
except Exception as _err_registro:  # sin core/ en el path, o archivo ausente
    _scripts_fase1 = None
    _TIMEOUT_SEG = 120
    _FALLA_REGISTRO = _err_registro

import customtkinter as ctk

# OPT-P0-V1 coordinador unico: un trabajo a la vez.
try:
    from core.sistema.coordinador_trabajos import (
        tomar as _coord_tomar, liberar as _coord_liberar,
        ocupado_por_otro as _coord_ocupado)
except Exception:
    def _coord_tomar(dueno, nombre="trabajo"):
        return True
    def _coord_liberar(dueno):
        return False
    def _coord_ocupado(dueno):
        return False

try:
    from PIL import Image
except Exception:
    Image = None

COLOR = "#800080"


def _permiso(clave):
    """ROLES-BD-V1: permiso por acción; sin sesión, nada."""
    try:
        from core import sesion as _sesion_roles
        return bool(_sesion_roles.tiene_permiso(clave))
    except Exception:
        return False


def _color_perfil(theme, default=COLOR):
    """Color principal de XentinelX, desde el ThemeManager si existe."""
    try:
        if theme is not None and hasattr(theme, "get_ai_color"):
            c = theme.get_ai_color("xentinelx", "primary")
            if c:
                return c
        if theme is not None and hasattr(theme, "get_ai_profile"):
            perfil = theme.get_ai_profile("xentinelx") or {}
            if isinstance(perfil, dict) and perfil.get("primary"):
                return perfil["primary"]
    except Exception:
        pass
    return default

__all__ = [n for n in dir() if not n.startswith("__")]
