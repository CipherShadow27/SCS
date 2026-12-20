# SALUD-MANADA-PNX-V1
# core/pnx_health.py — Salud de la manada (PrimeNodeX).
# Catálogo único de chequeos PNX, permisos por rol y resumen para
# Génesis. Los chequeos normales son solo lectura y sin root;
# SMART completo es pkexec separado y exige scripts.root (FIXER).
import json
import subprocess
import sys
from pathlib import Path

CHECKS = {
    "plan": ("Salud de la manada", "TrinityOX/pnx/scs_pnx_plan_builder.py",
             "modules.run"),
    "disk": ("Discos", "TrinityOX/pnx/scs_pnx_disk_health.sh",
             "modules.run"),
    "boot": ("Arranque", "TrinityOX/pnx/scs_pnx_boot_doctor.sh",
             "modules.run"),
    "hygiene": ("Higiene", "TrinityOX/pnx/scs_pnx_cyber_hygiene.sh",
                "modules.run"),
    "smart_full": ("SMART completo", None, "scripts.root"),
}
ROLES = {
    "FIXER": ("plan", "disk", "boot", "hygiene", "smart_full"),
    "RUNNER": ("plan", "disk", "boot", "hygiene"),
    "GHOST": ("plan", "disk", "boot", "hygiene"),
    "VIGÍA": (),
}


def root_of(start=None):
    here = Path(start or __file__).resolve()
    for base in [here.parent, *here.parents, Path.cwd()]:
        if (base / "main.py").is_file():
            return base
    return Path.cwd()


def allowed(check, permissions):
    """permissions: iterable/dict de claves; VIGÍA no ejecuta."""
    item = CHECKS.get(check)
    if item is None:
        return False
    keys = permissions.keys() if isinstance(permissions, dict) else permissions
    return item[2] in set(keys or ())


def command_for(check, root=None):
    item = CHECKS.get(check)
    if item is None or item[1] is None:
        return None
    path = root_of(root) / item[1]
    return [sys.executable, str(path)] if path.suffix == ".py" else ["bash", str(path)]


def run_plan(root=None, timeout=120):
    """Corre PLANWEAVER --json; devuelve dict, nunca inventa salud."""
    cmd = command_for("plan", root)
    if not cmd or not Path(cmd[1]).is_file():
        return {"estado": "NO_VALIDADO", "atencion": False,
                "alertas": ["scs_pnx_plan_builder.py no encontrado"],
                "plan": []}
    try:
        proc = subprocess.run(cmd + ["--json"], capture_output=True,
                              text=True, timeout=timeout,
                              stdin=subprocess.DEVNULL)
        data = json.loads(proc.stdout)
        if not isinstance(data, dict) or "estado" not in data:
            raise ValueError("resumen inválido")
        return data
    except Exception as exc:
        return {"estado": "NO_VALIDADO", "atencion": False,
                "alertas": [f"Salud de la manada NO VALIDADA: {type(exc).__name__}"],
                "plan": []}


def card_message(data):
    """Mensaje corto solo si hay atención; None si sano/no validado."""
    if not data or not data.get("atencion"):
        return None
    alerts = data.get("alertas") or []
    first = str(alerts[0])[:110] if alerts else "revisa el plan en PrimeNodeX"
    return f"Salud de la manada: {first} Respira, te dejo el plan."


def smart_devices(runner=subprocess.run):
    try:
        proc = runner(["lsblk", "-d", "-n", "-o", "NAME,TYPE"],
                      capture_output=True, text=True, timeout=10)
        return ["/dev/" + line.split()[0] for line in proc.stdout.splitlines()
                if len(line.split()) == 2 and line.split()[1] == "disk"
                and line.split()[0].replace("_", "").isalnum()]
    except Exception:
        return []


def resolver_herramienta(nombre):
    """IA-COLECTIVA-V2: PATH + /usr/sbin etc. smartctl/chkrootkit no
    estan en el PATH de usuario en Debian; no declarar no instalado."""
    import os, shutil
    ruta = shutil.which(nombre)
    if ruta:
        return ruta
    for base in ("/usr/sbin", "/sbin", "/usr/bin", "/bin"):
        candidata = os.path.join(base, nombre)
        if os.path.isfile(candidata) and os.access(candidata, os.X_OK):
            return candidata
    return None


def smart_full_command(device):
    """Comando fijo pkexec+smartctl absoluto; device validado, sin shell."""
    if not device.startswith("/dev/") or not device[5:].replace("_", "").isalnum():
        return None
    pkexec = resolver_herramienta("pkexec")
    smartctl = resolver_herramienta("smartctl")
    if not pkexec or not smartctl:
        return None
    return [pkexec, smartctl, "-H", "-A", device]
