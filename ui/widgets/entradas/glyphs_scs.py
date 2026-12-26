"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     glyphs_scs.py
 @Description: forja gliflos para la ventana de validador 
 ============================================================
"""

import datetime
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw
import customtkinter as ctk

BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

def forjar_glifo(tipo: str, color: str = "#e61938", size: int = 18) -> ctk.CTkImage:
    s = size * 2
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    w = 3

    if tipo == "operador":
        draw.ellipse([s*0.32, s*0.15, s*0.68, s*0.51], outline=color, width=w)
        draw.arc([s*0.18, s*0.55, s*0.82, s*1.1], start=180, end=360, fill=color, width=w)

    elif tipo == "candado":
        draw.rectangle([s*0.22, s*0.45, s*0.78, s*0.88], outline=color, width=w)
        draw.arc([s*0.30, s*0.15, s*0.70, s*0.65], start=180, end=360, fill=color, width=w)

    elif tipo == "totp_reloj":
        draw.ellipse([s*0.15, s*0.15, s*0.85, s*0.85], outline=color, width=w)
        draw.line([s*0.5, s*0.28, s*0.5, s*0.52, s*0.68, s*0.62], fill=color, width=w)

    elif tipo == "qr_matriz":
        draw.rectangle([s*0.15, s*0.15, s*0.45, s*0.45], outline=color, width=w)
        draw.rectangle([s*0.55, s*0.15, s*0.85, s*0.45], outline=color, width=w)
        draw.rectangle([s*0.15, s*0.55, s*0.45, s*0.85], outline=color, width=w)
        draw.rectangle([s*0.6, s*0.6, s*0.82, s*0.82], fill=color)

    elif tipo == "ojo_abierto":
        draw.arc([s*0.1, s*0.25, s*0.9, s*0.75], start=0, end=180, fill=color, width=w)
        draw.arc([s*0.1, s*0.25, s*0.9, s*0.75], start=180, end=360, fill=color, width=w)
        draw.ellipse([s*0.38, s*0.38, s*0.62, s*0.62], fill=color)

    elif tipo == "ojo_cerrado":
        draw.arc([s*0.1, s*0.25, s*0.9, s*0.75], start=0, end=180, fill=color, width=w)
        draw.line([s*0.2, s*0.8, s*0.8, s*0.2], fill=color, width=w)

    elif tipo == "cerberus_escudo":
        puntos = [(s*0.5, s*0.1), (s*0.85, s*0.25), (s*0.85, s*0.55), (s*0.5, s*0.9), (s*0.15, s*0.55), (s*0.15, s*0.25)]
        draw.polygon(puntos, outline=color, width=w)

    elif tipo == "xentinel_alerta":
        puntos = [(s*0.5, s*0.12), (s*0.9, s*0.85), (s*0.1, s*0.85)]
        draw.polygon(puntos, outline=color, width=w)
        draw.line([s*0.5, s*0.38, s*0.5, s*0.62], fill=color, width=w)
        draw.ellipse([s*0.47, s*0.70, s*0.53, s*0.76], fill=color)

    img = img.resize((size, size), Image.Resampling.LANCZOS)
    return ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))
