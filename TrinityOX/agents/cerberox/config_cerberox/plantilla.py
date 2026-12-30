from pathlib import Path

# 1. Raíz de este agente (sube 2 niveles desde config_cerberox/paths.py)
AGENT_ROOT = Path(__file__).resolve().parent.parent

# 2. Raíz de TrinityOX (detecta automáticamente si vive dentro de agents/ o directo en TrinityOX/)
TRINITY_ROOT = AGENT_ROOT.parent.parent if AGENT_ROOT.parent.name == "agents" else AGENT_ROOT.parent
SHARED_DIR = TRINITY_ROOT / "shared"

# ==========================================
# RUTAS INTERNAS DE CERBEROX
# ==========================================
CONFIG_DIR = AGENT_ROOT / "config_cerberox"

# Assets (Recursos visuales y audio)
ASSETS_DIR = AGENT_ROOT / "assets_cerberox"
FONTS_DIR = ASSETS_DIR / "fonts_cerberox"
IMAGES_DIR = ASSETS_DIR / "images_cerberox"
SOUNDS_DIR = ASSETS_DIR / "sounds_cerberox"

# Runtime (Datos y Logs locales - ignorados en Git)
RUNTIME_DIR = AGENT_ROOT / "runtime_cerberox"
DATA_DIR = RUNTIME_DIR / "data_cerberox"
LOGS_DIR = RUNTIME_DIR / "logs_cerberox"

# ==========================================
# RUTAS COMPARTIDAS (ECOSISTEMA TRINITYOX)
# ==========================================
UTIL_DECK_DIR = SHARED_DIR / "util_deck"
VAULT_DIR = SHARED_DIR / "vault"
SHARED_LOGS_DIR = SHARED_DIR / "shared_logs"
TELEMETRY_DIR = SHARED_DIR / "telemetry_sanitized"

# Crea automáticamente las carpetas de runtime si no existen
DATA_DIR.mkdir(parents=True, exist_ok=True)
LOGS_DIR.mkdir(parents=True, exist_ok=True)


# --- A. Importar rutas de archivos (imágenes, sonidos, logs, bases de datos) ---
from config_cerberox.paths import (
    IMAGES_DIR,
    SOUNDS_DIR,
    FONTS_DIR,
    LOGS_DIR,
    DATA_DIR,
    TELEMETRY_DIR,
)

# --- B. Importar módulos internos de Cerberox ---
from ui_cerberox.enters_cerberox.scs_turns import PALETA, get_shift_info
from ui_cerberox.dashboard_cerberox.terminal_tnx import TerminalEnVivo
from ui_cerberox.widgets_cerberox.crimson_optic import CerberusDaemon
from engine_cerberox.logic_cerberox.net_watcher import NetworkWatcher

# --- C. Ejemplos de uso con pathlib (usa "/" para unir rutas) ---
icono_path = IMAGES_DIR / "cerberus_logo.png"
alerta_wav = SOUNDS_DIR / "alarm.wav"
archivo_log = LOGS_DIR / "activity.log"
