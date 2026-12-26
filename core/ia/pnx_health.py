# PNX-UNIFICADO-V1
"""Salud PNX sobre el registro unico (core/registro_chequeos.py).

Compatibilidad con la UI anterior: CHECKS, allowed, command_for,
run_plan, card_message, smart_devices, resolver_herramienta,
smart_full_command. Nuevo: smart_full_command_todos() = una sola
elevacion pkexec para todos los discos.
"""
import re
import subprocess
import sys
from pathlib import Path

try:
    from core.registro.registro_chequeos import (POR_CLAVE, SALUD, comando_para,
                                        estado_herramienta,
                                        resolver_herramienta, root_of)
except Exception:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from core.registro.registro_chequeos import (POR_CLAVE, SALUD, comando_para,
                                        estado_herramienta,
                                        resolver_herramienta, root_of)

CHECKS = {
    "plan": ("Salud de la manada", "pnx_salud", "modules.run"),
    "disk": ("Discos", "pnx_discos", "modules.run"),
    "boot": ("Arranque", "pnx_arranque", "modules.run"),
    "higiene": ("Higiene", "pnx_higiene", "modules.run"),
    "smart_full": ("SMART completo", "pnx_smart", "scripts.root"),
}
ROLES = {
    "FIXER": ("plan", "disk", "boot", "higiene", "smart_full"),
    "RUNNER": ("plan", "disk", "boot", "higiene"),
    "GHOST": ("plan", "disk", "boot", "higiene"),
    "VIGIA": (),
    "VIGÍA": (),
}


def allowed(check, permissions):
    item = CHECKS.get(check)
    if not item:
        return False
    if isinstance(permissions, str):
        return check in ROLES.get(permissions.upper(), ())
    return item[2] in set(permissions or ())


def command_for(check, root=None):
    clave = SALUD.get(check, check)
    return comando_para(clave, root)


def run_plan(root=None, timeout=180):
    cmd = command_for("plan", root)
    if not cmd:
        return {"estado": "NO_VALIDADO",
                "alertas": ["plan_builder ausente en registro"],
                "plan": ["Revisa la autoprueba del registro."]}
    proc = subprocess.run(cmd, capture_output=True, text=True,
                          timeout=timeout, stdin=subprocess.DEVNULL)
    return {"estado": "ATENCION" if proc.returncode == 2 else "OK",
            "salida": proc.stdout + proc.stderr,
            "codigo": proc.returncode}


def card_message(data):
    if isinstance(data, dict) and data.get("estado") == "ATENCION":
        return "Salud de la manada: revisa el plan que te deje."
    return "Salud de la manada en orden."


def smart_devices(runner=subprocess.run):
    lsblk = resolver_herramienta("lsblk")
    if not lsblk:
        return []
    try:
        proc = runner([lsblk, "-dno", "NAME,TYPE"], capture_output=True,
                      text=True, timeout=15, stdin=subprocess.DEVNULL)
    except Exception:
        return []
    devs = []
    for linea in proc.stdout.splitlines():
        partes = linea.split()
        if len(partes) >= 2 and partes[1] == "disk":
            dev = "/dev/" + partes[0]
            if re.match(r"^/dev/(sd[a-z]+|nvme\d+n\d+|mmcblk\d+)$", dev):
                devs.append(dev)
    return devs


def smart_estado():
    """NO INSTALADO / SIN PERMISO / OK para SMART completo."""
    if not resolver_herramienta("smartctl"):
        return "NO INSTALADO"
    if not resolver_herramienta("pkexec"):
        return "SIN PERMISO"
    return "OK"


def smart_full_command(device):
    """Compatibilidad: un disco, pkexec + smartctl absoluto."""
    if not re.match(r"^/dev/(sd[a-z]+|nvme\d+n\d+|mmcblk\d+)$",
                    str(device)):
        return None
    pkexec = resolver_herramienta("pkexec")
    smartctl = resolver_herramienta("smartctl")
    if not pkexec or not smartctl:
        return None
    return [pkexec, smartctl, "-H", "-A", device]


def smart_full_command_todos(root=None, devices=None):
    """Una elevacion: pkexec corre disk_health modo smart.

    DISK-PNX-V1 el boton SMART completo ya no usa el helper
    aparte sin contrato: eleva una sola vez y el script de
    discos, ya como root, inventaria y lee SMART de todos los
    discos emitiendo evidencia scs.result/1 al plan. Sin
    shell y sin dispositivos en la linea de comandos."""
    pkexec = resolver_herramienta("pkexec")
    bash = resolver_herramienta("bash")
    if not pkexec or not bash \
            or not resolver_herramienta("smartctl"):
        return None
    if devices is not None:
        devs = [d for d in devices
                if re.match(
                    r"^/dev/(sd[a-z]+|nvme\d+n\d+|mmcblk\d+)$",
                    d)]
        if not devs:
            return None
    script = (root_of(root) / "TrinityOX" / "pnx" / "bio_chassis" /
              "scs_pnx_disk_health.sh")  # SMART-RUTA-PNX-V1
    if not script.is_file():
        return None
    return [pkexec, bash, str(script), "smart"]
