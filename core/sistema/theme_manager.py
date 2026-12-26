"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     theme_manager.py
@Description: 
============================================================
"""
import json
from core.sistema.resource_manager import Config

class ThemeManager:
    _theme_data = None

    @classmethod
    def load_theme(cls):
        if cls._theme_data is None:
            with open(Config.THEMES, "r") as f:
                cls._theme_data = json.load(f)
        return cls._theme_data

    # Acceso a colores (bg_primary, bg_secondary, text_main, text_dim)
    @classmethod
    def get_color(cls, key):
        return cls.load_theme()["colors"].get(key)

    # Acceso a perfiles (primenodex, xentinelx, cypherx)
    @classmethod
    def get_ai_profile(cls, ai_key):
        return cls.load_theme()["ai_profiles"].get(ai_key, {})

    # Acceso a estados (idle, processing, alert, offline)
    @classmethod
    def get_status_color(cls, status_key):
        return cls.load_theme()["status_states"].get(status_key)

    # Acceso a dimensiones (border_radius, padding_standard)
    @classmethod
    def get_dimension(cls, key):
        return cls.load_theme()["dimensions"].get(key)

    # Acceso a layout (sidebar_width, footer_height, font_terminal, bg_darker)
    @classmethod
    def get_layout(cls, key):
        return cls.load_theme()["layout"].get(key)

    # Helper para fuentes (con conversión a tupla para CTk)
    @classmethod
    def get_font(cls, key):
        font_data = cls.get_layout(key)
        return tuple(font_data) if isinstance(font_data, list) else font_data
    # --- PUENTE DE COMPATIBILIDAD (Para archivos antiguos) ---
    @classmethod
    def get_ai_color(cls, ai_key, attribute="primary"):
        # Esto redirige la petición vieja a tu estructura de perfiles actual
        return cls.get_ai_profile(ai_key).get(attribute)