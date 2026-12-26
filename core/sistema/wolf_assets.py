"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     wolf_assets.py
 @Description:Carga y cachea los emblemas de los 3 lobos
 ============================================================
"""

import os
from PIL import Image
import customtkinter as ctk

class WolfAssetManager:
    """Carga y cachea los emblemas de los 3 lobos (PNX, XNX, CPX) con fusión limpia sobre fondo oscuro."""

    ARCHIVOS_LOBOS = {
        "PrimeNodeX": ("wolf_pnx.png", "#00ff00"),
        "XentinelX": ("wolf_xnx.png", "#c86bff"),
        "CypherX": ("wolf_cpx.png", "#ff3b30"),
    }

    def __init__(self, assets_dir: str, bg_color: str = "#0a0a0a"):
        self.assets_dir = assets_dir
        self.bg_color = bg_color
        self._cache = {}

    def obtener_lobo(self, agente: str, size: tuple[int, int] = (64, 64), alpha: float = 1.0) -> ctk.CTkImage | None:
        clave = (agente, size, round(alpha, 2))
        if clave in self._cache:
            return self._cache[clave]

        info = self.ARCHIVOS_LOBOS.get(agente)
        if not info:
            return None

        ruta = os.path.join(self.assets_dir, info[0])
        if not os.path.exists(ruta):
            return None

        img = Image.open(ruta).convert("RGBA").resize(size, Image.Resampling.LANCZOS)
        fondo = Image.new("RGBA", size, self.bg_color)
        compuesta = Image.alpha_composite(fondo, img)

        if alpha < 1.0:
            compuesta = Image.blend(fondo, compuesta, max(0.0, min(1.0, alpha)))

        ctk_img = ctk.CTkImage(light_image=compuesta, dark_image=compuesta, size=size)
        self._cache[clave] = ctk_img
        return ctk_img

    def obtener_emblema_bsl(self, nombre_archivo: str = "logo_bsl.png", size: tuple[int, int] = (72, 72)) -> ctk.CTkImage | None:
        clave = ("BSL", nombre_archivo, size)
        if clave in self._cache:
            return self._cache[clave]

        ruta = os.path.join(self.assets_dir, nombre_archivo)
        if not os.path.exists(ruta):
            return None

        img = Image.open(ruta).convert("RGBA").resize(size, Image.Resampling.LANCZOS)
        fondo = Image.new("RGBA", size, self.bg_color)
        compuesta = Image.alpha_composite(fondo, img)

        ctk_img = ctk.CTkImage(light_image=compuesta, dark_image=compuesta, size=size)
        self._cache[clave] = ctk_img
        return ctk_img
