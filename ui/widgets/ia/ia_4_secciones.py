"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.2.5-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     ia_4_secciones.py
@Description: Widgets 4 secciones IA: plan, 
chat Deck y pulso de recursos.
Mismo esqueleto validado en PrimeNodeX, parametrizado por IA.
Sin scripts: solo presentacion, expediente redactado y chat
existente (comandos delegantes + ChatTrinity por IA).
============================================================
"""

import os, time
from pathlib import Path
try:
    import customtkinter as ctk
except Exception:
    ctk = None

_PREV = {}

def _hijos():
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
        pid = pila.pop(); salida.append(pid)
        pila.extend(hijos.get(pid, []))
    return salida

def recursos():
    """(cpu_hijos_%, ram_hijos_mib, cpu_sistema_%, ram_sistema_%) reales."""
    ahora = time.monotonic(); ticks = 0; rss_kb = 0
    for pid in _hijos():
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
        vals = [int(x) for x in Path('/proc/stat').read_text().splitlines()[0].split()[1:]]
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
    cpu_hijos = cpu_sistema = 0.0
    if _PREV:
        dt = max(ahora - _PREV['t'], 0.01)
        hz = os.sysconf('SC_CLK_TCK') if hasattr(os, 'sysconf') else 100
        cpu_hijos = max(0.0, (ticks - _PREV['ticks']) / hz / dt * 100.0)
        dtot = cpu_total - _PREV['total']
        if dtot > 0:
            cpu_sistema = max(0.0, 100.0 * (1 - (cpu_idle - _PREV['idle']) / dtot))
    _PREV.update(t=ahora, ticks=ticks, total=cpu_total, idle=cpu_idle)
    return (min(cpu_hijos, 100.0), rss_kb / 1024.0,
            min(cpu_sistema, 100.0), ram_pct)

if ctk is not None:
    # CORRECCIONES-PERSONALIDAD-IA-V4 Plan Guiado PrimeNodeX carpeta.
    from ui.widgets.ia.ia_personalidad import (
        PlanGuiadoPNX as IAPlanPanel)

    # CORRECCIONES-PERSONALIDAD-IA-V4 Deck con personalidad por IA.
    from ui.widgets.ia.ia_personalidad import (
        DeckPersonalidad as IADeckChat)
else:
    IAPlanPanel = None
    IADeckChat = None
