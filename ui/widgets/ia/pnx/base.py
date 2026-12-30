"""PNX: imports, permisos y utilidades compartidas."""
# CORRECCIONES-PERSONALIDAD-IA-V5 pantalla con personalidad
# PNX-CHAT-DECK-V1 titulo chat PrimeNodeX-Deck
"""
BIGSHADOW LABS | Shadow Core Security
PrimeNodeX Engine 0.1.0-beta "Genesis"
Author: CypherWolf

@Module: pnx.py
@Description: Pantalla de PrimeNodeX (PNX) con terminal embebida.
    Copia este archivo a ui/widgets/ia/pnx/pantalla.py, reemplazando el
    esqueleto vacío. El dashboard lo importa como PrimeNodeXFrame
    (y también como PNXFrame, por compatibilidad).

    La terminal corre dentro de la misma ventana, sin abrir
    otra ventana. Los scripts corren en un hilo aparte para
    que la interfaz no se congele.
"""

import os
import queue
import subprocess
import threading
import time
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

COLOR = "#00cc00"


def _permiso(clave):
    """ROLES-BD-V1: permiso por acción; sin sesión, nada."""
    try:
        from core import sesion as _sesion_roles
        return bool(_sesion_roles.tiene_permiso(clave))
    except Exception:
        return False


def _color_perfil(theme, default=COLOR):
    """Color principal de PrimeNodeX, desde el ThemeManager si existe."""
    try:
        if theme is not None and hasattr(theme, "get_ai_color"):
            c = theme.get_ai_color("primenodex", "primary")
            if c:
                return c
        if theme is not None and hasattr(theme, "get_ai_profile"):
            perfil = theme.get_ai_profile("primenodex") or {}
            if isinstance(perfil, dict) and perfil.get("primary"):
                return perfil["primary"]
    except Exception:
        pass
    return default



# PNX-4-SECCIONES-AJUSTE-V2 recursos reales desde /proc, sin aleatorio.
_PNX_RES_PREV = {}

def _pnx_hijos():
    """PIDs descendientes de este proceso (el script en turno)."""
    hijos = {}
    try:
        for d in Path('/proc').iterdir():
            if not d.name.isdigit():
                continue
            try:
                for linea in (d / 'status').read_text(errors='ignore').splitlines():
                    if linea.startswith('PPid:'):
                        hijos.setdefault(int(linea.split()[1]), []).append(int(d.name))
                        break
            except Exception:
                continue
    except Exception:
        return []
    salida, pila = [], list(hijos.get(os.getpid(), []))
    while pila:
        pid = pila.pop()
        salida.append(pid)
        pila.extend(hijos.get(pid, []))
    return salida

def _pnx_recursos():
    """(cpu_hijos_%, ram_hijos_mib, cpu_sistema_%, ram_sistema_%) reales.

    CPU hijos: delta utime+stime de /proc/<pid>/stat entre muestras
    (100% = un nucleo). RAM hijos: suma VmRSS. Sistema: /proc/stat y
    /proc/meminfo. Sin hijos, cpu/ram hijos = 0 y manda el sistema.
    """
    ahora = time.monotonic()
    ticks = 0
    rss_kb = 0
    for pid in _pnx_hijos():
        try:
            stat = Path('/proc/%d/stat' % pid).read_text(errors='ignore')
            campos = stat.rsplit(')', 1)[1].split()
            ticks += int(campos[11]) + int(campos[12])
        except Exception:
            pass
        try:
            for linea in Path('/proc/%d/status' % pid).read_text(errors='ignore').splitlines():
                if linea.startswith('VmRSS:'):
                    rss_kb += int(linea.split()[1]); break
        except Exception:
            pass
    cpu_total = cpu_idle = 0
    try:
        campos = Path('/proc/stat').read_text().splitlines()[0].split()[1:]
        vals = [int(x) for x in campos]
        cpu_total, cpu_idle = sum(vals), vals[3] + (vals[4] if len(vals) > 4 else 0)
    except Exception:
        pass
    ram_pct = 0.0
    try:
        info = {}
        for linea in Path('/proc/meminfo').read_text().splitlines():
            k, _, v = linea.partition(':')
            info[k] = int(v.split()[0]) if v.split() else 0
        if info.get('MemTotal'):
            ram_pct = 100.0 * (1 - info.get('MemAvailable', 0) / info['MemTotal'])
    except Exception:
        pass
    prev = _PNX_RES_PREV
    cpu_hijos = cpu_sistema = 0.0
    if prev:
        dt = max(ahora - prev['t'], 0.01)
        hz = os.sysconf('SC_CLK_TCK') if hasattr(os, 'sysconf') else 100
        cpu_hijos = max(0.0, (ticks - prev['ticks']) / hz / dt * 100.0)
        dtot = cpu_total - prev['total']
        if dtot > 0:
            cpu_sistema = max(0.0, 100.0 * (1 - (cpu_idle - prev['idle']) / dtot))
    _PNX_RES_PREV.update(t=ahora, ticks=ticks, total=cpu_total, idle=cpu_idle)
    return (min(cpu_hijos, 100.0), rss_kb / 1024.0,
            min(cpu_sistema, 100.0), ram_pct)

__all__ = [n for n in dir() if not n.startswith("__")]
