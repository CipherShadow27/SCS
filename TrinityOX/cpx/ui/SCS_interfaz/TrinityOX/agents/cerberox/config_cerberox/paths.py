from pathlib import Path

# 1. Raíz de este agente
AGENT_ROOT = Path(__file__).resolve().parent.parent

# 2. Raíz de TrinityOX (detecta automáticamente si vive dentro de agents/ o directo en TrinityOX/)
TRINITY_ROOT = AGENT_ROOT.parent.parent if AGENT_ROOT.parent.name == "agents" else AGENT_ROOT.parent
SHARED_DIR = TRINITY_ROOT / "shared"

# ==========================================
# RUTAS INTERNAS DE CERBEROX
# ==========================================
CONFIG_DIR = AGENT_ROOT / "config_cerberox"

ASSETS_DIR = AGENT_ROOT / "assets_cerberox"
FONTS_DIR = ASSETS_DIR / "fonts_cerberox"
IMAGES_DIR = ASSETS_DIR / "images_cerberox"
SOUNDS_DIR = ASSETS_DIR / "sounds_cerberox"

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
