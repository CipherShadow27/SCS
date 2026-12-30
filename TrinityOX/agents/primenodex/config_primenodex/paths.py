from pathlib import Path

# 1. Raíz del agente actual y detección automática de su nombre (ej. 'cerberox', 'primenodex')
AGENT_ROOT = Path(__file__).resolve().parent.parent
AGENT_NAME = AGENT_ROOT.name

# 2. Raíz de TrinityOX y carpeta compartida (shared/)
TRINITY_ROOT = AGENT_ROOT.parent.parent if AGENT_ROOT.parent.name == "agents" else AGENT_ROOT.parent
SHARED_DIR = TRINITY_ROOT / "shared"

# ==========================================
# RUTAS INTERNAS DEL AGENTE (DINÁMICAS)
# ==========================================
CONFIG_DIR = AGENT_ROOT / f"config_{AGENT_NAME}"

# Engine (IA, Lógica y Sistema)
ENGINE_DIR = AGENT_ROOT / f"engine_{AGENT_NAME}"
BRAIN_DIR = ENGINE_DIR / f"brain_{AGENT_NAME}"
LOGIC_DIR = ENGINE_DIR / f"logic_{AGENT_NAME}"
SYSTEM_DIR = ENGINE_DIR / f"system_{AGENT_NAME}"

# UI (Interfaz Visual)
UI_DIR = AGENT_ROOT / f"ui_{AGENT_NAME}"
DASHBOARD_DIR = UI_DIR / f"dashboard_{AGENT_NAME}"
EFFECTS_DIR = UI_DIR / f"effects_{AGENT_NAME}"
ENTERS_DIR = UI_DIR / f"enters_{AGENT_NAME}"
WIDGETS_DIR = UI_DIR / f"widgets_{AGENT_NAME}"

# Assets (Recursos Estáticos)
ASSETS_DIR = AGENT_ROOT / f"assets_{AGENT_NAME}"
FONTS_DIR = ASSETS_DIR / f"fonts_{AGENT_NAME}"
IMAGES_DIR = ASSETS_DIR / f"images_{AGENT_NAME}"
SOUNDS_DIR = ASSETS_DIR / f"sounds_{AGENT_NAME}"

# Runtime (Datos y Logs locales - ignorados en Git)
RUNTIME_DIR = AGENT_ROOT / f"runtime_{AGENT_NAME}"
DATA_DIR = RUNTIME_DIR / f"data_{AGENT_NAME}"
LOGS_DIR = RUNTIME_DIR / f"logs_{AGENT_NAME}"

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

