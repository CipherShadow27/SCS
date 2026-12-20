# core/kernel_config.py — Preferencias de KERNEL (solo stdlib).
# Se guardan en config/kernel_prefs.json dentro de la instalación.
# Nunca guarda contraseñas ni llaves: solo preferencias de interfaz.
import json
import os
import shutil
import subprocess
import time
from datetime import datetime
from pathlib import Path

DEFECTOS = {
    "idioma": "es",
    "formato_regional": "es-MX",
    "recordar_usuario": False,
    "ultimo_usuario": "",
    "apertura_automatica": False,
    "volver_segundo_plano": "reanudar",   # reanudar | login
    "canal_actualizaciones": "estable",   # estable | beta
    "logger_nivel": "info",               # debug | info | warn | error
    "logger_silencio_produccion": False,
    "ultima_limpieza_cache": "",
}
FORMATOS = {
    "es-MX": "%d/%m/%Y %H:%M",
    "es-ES": "%d/%m/%Y %H:%M",
    "en-US": "%m/%d/%Y %I:%M %p",
    "ISO": "%Y-%m-%d %H:%M",
}


def _raiz(raiz=None):
    if raiz:
        return Path(raiz)
    for base in [Path(__file__).resolve().parents[1], Path.cwd()]:
        if (base / "main.py").is_file():
            return base
    return Path.cwd()


def ruta_prefs(raiz=None):
    return _raiz(raiz) / "config" / "kernel_prefs.json"


def leer_prefs(raiz=None):
    prefs = dict(DEFECTOS)
    try:
        datos = json.loads(ruta_prefs(raiz).read_text(encoding="utf-8"))
        if isinstance(datos, dict):
            for clave in DEFECTOS:
                if clave in datos:
                    prefs[clave] = datos[clave]
    except Exception:
        pass
    if prefs["formato_regional"] not in FORMATOS:
        prefs["formato_regional"] = "es-MX"
    if prefs["volver_segundo_plano"] not in ("reanudar", "login"):
        prefs["volver_segundo_plano"] = "reanudar"
    if prefs["canal_actualizaciones"] not in ("estable", "beta"):
        prefs["canal_actualizaciones"] = "estable"
    if prefs["logger_nivel"] not in ("debug", "info", "warn", "error"):
        prefs["logger_nivel"] = "info"
    return prefs


def guardar_prefs(cambios, raiz=None):
    prefs = leer_prefs(raiz)
    for clave, valor in (cambios or {}).items():
        if clave in DEFECTOS:
            prefs[clave] = valor
    ruta = ruta_prefs(raiz)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_suffix(".json.tmp-kernel")
    temporal.write_text(json.dumps(prefs, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")
    temporal.replace(ruta)
    return prefs


def formatear_fecha(momento=None, raiz=None):
    prefs = leer_prefs(raiz)
    momento = momento or datetime.now()
    return momento.strftime(FORMATOS[prefs["formato_regional"]])


def _ruta_autostart():
    base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    return base / "autostart" / "scs-app.desktop"


def aplicar_apertura_automatica(activa, raiz=None):
    """Crea o retira el .desktop de autostart del usuario (opt-in)."""
    ruta = _ruta_autostart()
    if not activa:
        try:
            ruta.unlink()
        except FileNotFoundError:
            pass
        guardar_prefs({"apertura_automatica": False}, raiz)
        return "Apertura automática desactivada."
    raiz = _raiz(raiz)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(
        "[Desktop Entry]\nType=Application\nName=SCS_App\n"
        "Comment=BigShadow Labs - Core System\n"
        f"Exec=python3 {raiz / 'main.py'}\n"
        f"Path={raiz}\nTerminal=false\nX-GNOME-Autostart-enabled=true\n",
        encoding="utf-8")
    guardar_prefs({"apertura_automatica": True}, raiz)
    return "Apertura automática activada para el próximo inicio de sesión."


def comprobar_actualizaciones(raiz=None, timeout=8):
    """Comprobación manual contra el remoto git de la instalación.

    No descarga ni instala nada. Sin git, sin remoto o sin red declara
    NO VALIDADO: nunca inventa un «estás al día»."""
    raiz = _raiz(raiz)
    canal = leer_prefs(raiz)["canal_actualizaciones"]
    if not shutil.which("git") or not (raiz / ".git").exists():
        return ("NO VALIDADO: esta instalación no tiene fuente de "
                f"actualización comprobable (canal {canal}).")
    def _git(*args):
        r = subprocess.run(["git", "-C", str(raiz)] + list(args),
                           capture_output=True, text=True, timeout=timeout)
        return r.stdout.strip() if r.returncode == 0 else ""
    try:
        local = _git("rev-parse", "HEAD")
        remoto = _git("ls-remote", "origin", "HEAD").split()[0]
    except Exception:
        return ("NO VALIDADO: no se pudo comprobar (sin red o sin "
                f"acceso al remoto, canal {canal}).")
    if not local or not remoto:
        return f"NO VALIDADO: respuesta incompleta del remoto (canal {canal})."
    if local == remoto:
        return f"Sin cambios en el remoto (canal {canal}, {local[:7]})."
    return (f"Hay cambios en el remoto (canal {canal}): local {local[:7]} "
            f"→ remoto {remoto[:7]}. Instalar es decisión manual; "
            "SCS no descarga nada por su cuenta.")


def _tamano(ruta):
    total = 0
    for dirpath, _dirs, files in os.walk(ruta):
        for nombre in files:
            try:
                total += (Path(dirpath) / nombre).stat().st_size
            except OSError:
                pass
    return total


def limpiar_cache(raiz=None, proceso_hijo=None):
    """Limpia SOLO caché propia de SCS y cierra su proceso hijo si corre.

    Alcance declarado: __pycache__ de la instalación, .pytest_cache,
    data/cache y .cache/scs si existen. Nunca logs, nunca configuración,
    nunca procesos ajenos. Devuelve el reporte de lo limpiado."""
    raiz = _raiz(raiz)
    reporte = []
    if proceso_hijo is not None:
        try:
            if proceso_hijo.poll() is None:
                try:
                    os.killpg(os.getpgid(proceso_hijo.pid), 15)
                except Exception:
                    proceso_hijo.terminate()
                reporte.append("proceso hijo de SCS cerrado")
        except Exception:
            reporte.append("proceso hijo: NO VALIDADO al cerrar")
    objetivos = [raiz / ".pytest_cache", raiz / "data" / "cache",
                  raiz / ".cache" / "scs"]
    objetivos += sorted(raiz.rglob("__pycache__"))
    liberado, borrados = 0, 0
    for objetivo in objetivos:
        try:
            if objetivo.is_dir() and raiz in objetivo.resolve().parents:
                liberado += _tamano(objetivo)
                shutil.rmtree(objetivo, ignore_errors=True)
                borrados += 1
        except Exception:
            continue
    guardar_prefs({"ultima_limpieza_cache":
                   datetime.now().strftime("%Y-%m-%d %H:%M:%S")}, raiz)
    reporte.append(f"{borrados} carpeta(s) de caché, "
                   f"{liberado / 1048576:.1f} MiB liberados")
    return "Limpieza completa: " + "; ".join(reporte) + "."


def estado_cache(raiz=None):
    raiz = _raiz(raiz)
    total = 0
    for objetivo in [raiz / ".pytest_cache", raiz / "data" / "cache",
                     raiz / ".cache" / "scs"]:
        if objetivo.is_dir():
            total += _tamano(objetivo)
    for objetivo in raiz.rglob("__pycache__"):
        total += _tamano(objetivo)
    ultima = leer_prefs(raiz)["ultima_limpieza_cache"] or "sin registro"
    return f"{total / 1048576:.1f} MiB · última limpieza: {ultima}"
