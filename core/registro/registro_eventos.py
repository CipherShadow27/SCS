# core/registro_eventos.py — Registro estructurado profesional de SCS.
# Único escritor de logs/{accesos,errores,scripts,seguridad,sistema}.log.
# Una línea por evento: timestamp ISO | NIVEL | categoria | evento |
# usuario=<u> | resultado=<r> | detalle=<texto redactado>.
# Sin contraseñas, tokens, llaves, IP públicas ni argumentos sensibles:
# todo detalle pasa por redactar(). Append seguro entre hilos (lock),
# rotación ligera: al superar 512 KiB el archivo pasa a <nombre>.log.1
# (se conserva una generación) y se empieza uno nuevo.
import re
import threading
from datetime import datetime
from pathlib import Path

CATEGORIAS = ("accesos", "errores", "scripts", "seguridad", "sistema",
              "roles")  # ROLES-BD-V1
NIVELES = ("debug", "info", "warn", "error")
MAX_BYTES = 512 * 1024
MAX_DETALLE = 300
_lock = threading.Lock()
_RE_IP = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_RE_SECRETO = re.compile(
    r"(?i)\b(password|passwd|contrase\w*|token|api[_-]?key|secret\w*|"
    r"authorization|bearer|cookie|session)\b\s*[:=]?\s*\S+")
_RE_LARGO = re.compile(r"\b[A-Za-z0-9_\-]{32,}\b")
_RE_RUTA = re.compile(r"(?:/home/[^\s|]+|/root/[^\s|]+)")


def _raiz(raiz=None):
    if raiz:
        return Path(raiz)
    for base in [Path(__file__).resolve().parents[1], Path.cwd()]:
        if (base / "main.py").is_file():
            return base
    return Path.cwd()


def redactar(texto):
    """Quita secretos/IP/rutas personales y deja una sola línea segura."""
    t = str(texto or "").replace("\r", " ").replace("\n", " ")
    t = _RE_SECRETO.sub(r"\1=[REDACTADO]", t)
    t = _RE_IP.sub("[IP]", t)
    t = _RE_RUTA.sub("[ruta]", t)
    t = _RE_LARGO.sub("[REDACTADO]", t)
    t = t.replace("|", "/")
    return " ".join(t.split())[:MAX_DETALLE]


def _campo(valor, defecto="-"):
    t = redactar(valor).replace(" ", "_")
    return t or defecto


def _usuario_actual(usuario):
    if usuario:
        return usuario
    try:
        from core import sesion
        return sesion.usuario() or "-"
    except Exception:
        return "-"


def _rotar(ruta):
    try:
        if ruta.is_file() and ruta.stat().st_size >= MAX_BYTES:
            anterior = ruta.with_suffix(".log.1")
            anterior.unlink(missing_ok=True)
            ruta.replace(anterior)
    except OSError:
        pass


def registrar(categoria, evento, resultado="ok", detalle="",
              usuario=None, nivel="info", raiz=None):
    """Escribe un evento; nunca lanza (el registro no rompe la app)."""
    try:
        if categoria not in CATEGORIAS:
            categoria = "sistema"
        if nivel not in NIVELES:
            nivel = "info"
        carpeta = _raiz(raiz) / "logs"
        carpeta.mkdir(parents=True, exist_ok=True)
        ruta = carpeta / f"{categoria}.log"
        linea = (
            f"{datetime.now().astimezone().isoformat(timespec='seconds')} | "
            f"{nivel.upper()} | {categoria} | {_campo(evento)} | "
            f"usuario={_campo(_usuario_actual(usuario))} | "
            f"resultado={_campo(resultado)} | "
            f"detalle={redactar(detalle) or '-'}\n")
        with _lock:
            _rotar(ruta)
            with ruta.open("a", encoding="utf-8") as archivo:
                archivo.write(linea)
        return True
    except Exception:
        return False


def acceso(evento, usuario=None, resultado="ok", detalle=""):
    nivel = "warn" if resultado not in ("ok", "inicio") else "info"
    return registrar("accesos", evento, resultado, detalle, usuario, nivel)


def script(nombre, resultado, detalle="", usuario=None, ia=None):
    quien = f"{usuario or _usuario_actual(None)}"
    if ia:
        quien = f"{quien} via {ia}"
    nivel = "error" if resultado == "error" else (
        "warn" if resultado == "cancelado" else "info")
    # Solo el nombre del script: nunca argumentos (pueden ser sensibles).
    return registrar("scripts", Path(str(nombre)).name, resultado,
                     detalle, quien, nivel)


def error(modulo, detalle, resultado="error"):
    return registrar("errores", modulo, resultado, detalle, nivel="error")


def excepcion(modulo, exc):
    return error(modulo, f"{type(exc).__name__}: {exc}")


def seguridad(evento, resultado="ok", detalle="", nivel="info"):
    return registrar("seguridad", evento, resultado, detalle, nivel=nivel)


def sistema(evento, resultado="ok", detalle=""):
    return registrar("sistema", evento, resultado, detalle)


def roles(evento, resultado="ok", detalle="", usuario=None):
    nivel = "warn" if resultado not in ("ok", "inicio") else "info"
    return registrar("roles", evento, resultado, detalle, usuario, nivel)
