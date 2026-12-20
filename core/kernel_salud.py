# core/kernel_salud.py — Telemetría interna y logger estructurado.
# Todo local: nada sale del equipo. Módulo ilegible o ausente se declara.
import ast
import re
from datetime import datetime
from pathlib import Path

NIVELES = ("debug", "info", "warn", "error")
_PESO = {nivel: i for i, nivel in enumerate(NIVELES)}
_MODULOS = [
    ("Login", "ui/login_frame.py"),
    ("Cerberus", "ui/dashboard_frame.py"),
    ("Génesis", "ui/dashboard_frame.py"),
    ("PrimeNodeX", "ui/screens/pnx.py"),
    ("XentinelX", "ui/screens/xnx.py"),
    ("CypherX", "ui/screens/cpx.py"),
    ("Sensor .onion", "core/sensor_onion_tarjeta.py"),
    ("Chat Trinity", "brain/chat_brain.py"),
    ("KERNEL", "ui/screens/extras.py"),
]


def _raiz(raiz=None):
    if raiz:
        return Path(raiz)
    for base in [Path(__file__).resolve().parents[1], Path.cwd()]:
        if (base / "main.py").is_file():
            return base
    return Path.cwd()


def telemetria_modulos(raiz=None):
    """Estado por módulo sin ejecutar su código: presencia + sintaxis."""
    raiz = _raiz(raiz)
    salida = []
    for nombre, rel in _MODULOS:
        ruta = raiz / rel
        if not ruta.is_file():
            salida.append((nombre, "con fallo", f"no se encontró {rel}"))
            continue
        try:
            ast.parse(ruta.read_text(encoding="utf-8", errors="ignore"))
            salida.append((nombre, "en línea", rel))
        except SyntaxError as error:
            salida.append((nombre, "con fallo",
                           f"error de sintaxis línea {error.lineno}"))
        except OSError:
            salida.append((nombre, "NO VALIDADO", f"no se pudo leer {rel}"))
    return salida


def clasificar_linea(linea):
    texto = (linea or "").upper()
    if any(p in texto for p in ("ERROR", "CRITICAL", "FALLO", "TRACEBACK")):
        return "error"
    if any(p in texto for p in ("WARN", "WARNING", "ALERTA", "AVISO")):
        return "warn"
    if "DEBUG" in texto:
        return "debug"
    return "info"


def leer_logger(raiz=None, nivel_minimo="info", silencio_produccion=False,
                max_lineas=120):
    """Lee logs/*.log y filtra por nivel. Silencio en producción deja
    solo warn/error. Devuelve (texto, conteos_por_nivel)."""
    raiz = _raiz(raiz)
    minimo = _PESO.get(nivel_minimo, 1)
    if silencio_produccion:
        minimo = max(minimo, _PESO["warn"])
    carpeta = raiz / "logs"
    conteos = {nivel: 0 for nivel in NIVELES}
    if not carpeta.is_dir():
        return "Sin carpeta logs/ todavía. NO VALIDADO.", conteos
    visibles = []
    for ruta in sorted(carpeta.glob("*.log"))[-3:]:
        try:
            lineas = ruta.read_text(encoding="utf-8",
                                    errors="ignore").splitlines()
        except OSError:
            visibles.append(f"[error] {ruta.name}: NO VALIDADO al leer")
            conteos["error"] += 1
            continue
        for linea in lineas[-400:]:
            if not linea.strip():
                continue
            nivel = clasificar_linea(linea)
            conteos[nivel] += 1
            if _PESO[nivel] >= minimo:
                visibles.append(f"[{nivel}] {linea.strip()}")
    if not visibles:
        return ("Sin eventos en el nivel elegido. "
                f"Conteos: {conteos}."), conteos
    return "\n".join(visibles[-max_lineas:]), conteos


def marca_tiempo():
    return datetime.now().strftime("%H:%M:%S")
