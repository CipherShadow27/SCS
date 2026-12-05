"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0 Alpha "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     settings.py
@Description: Configuraciones principales.
============================================================
"""

# config/settings.py
from pathlib import Path

# La ruta base es la carpeta donde vive todo tu proyecto
BASE_DIR = Path(__file__).resolve().parent.parent

# Rutas del sistema (Para no escribir rutas "hardcoded" en el código)
TRINITYOX_DIR = BASE_DIR / "TrinityOX"
LOGS_DIR = BASE_DIR / "logs"
DB_DIR = BASE_DIR / "db"

# Asegurar que las carpetas existan al arrancar
def init_directories():
    for folder in [TRINITYOX_DIR, LOGS_DIR, DB_DIR]:
        folder.mkdir(parents=True, exist_ok=True)

# Llama a esto para preparar el terreno
init_directories()
