"""
============================================================
BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
Module:  CypherX Engine
Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
@Author:     CypherWolf
@Module:     resource_manager.py
@Description: 
============================================================
"""
from pathlib import Path
# ... Definición de la raíz del proyecto y activos ...
# ROOT_DIR es la raíz del repositorio (relativo a este archivo).
ROOT_DIR = Path(__file__).resolve().parent.parent.parent
ASSETS = ROOT_DIR / "assets"

class Fonts:
      JETBRAINS = ASSETS / "fonts" / "JetBrainsMono.ttf"
      ORBITRON = ASSETS / "fonts" / "Orbitron-Regular.ttf"
      ROBOTO = ASSETS / "fonts" / "Roboto-Regular.ttf"
      FONT_REGULAR = ASSETS / "fonts" / "Font-Regular.ttf"
      M1_CODE_NERD = ASSETS / "fonts" / "M+1CodeNerdFontMono-Regular.ttf"

class Images:
      BACKGROUND = ASSETS / "images"  / "background" / "bck_main.png"
      FAVICON = ASSETS / "images" / "favicon" / "bsl.svg"
      LOGO_RGB = ASSETS / "images" / "logo_bsl" / "main.png"
      LOGO_MONO = ASSETS / "images" / "logo_bsl" / "mono.png"
      LOGO_PURO = ASSETS / "images" / "logo_bsl" / "sintexto.png"

class Sounds:
      ALERTA_CPX = ASSETS / "sonidos" / "alerta_cpx.wav"
      CPX = ASSETS / "sonidos" / "cpx.wav"
      FIN = ASSETS / "sonidos" / "fin.wav"
      LOGIN_ERROR = ASSETS / "sonidos" / "login_error.wav"
      LOGIN_OK = ASSETS / "sonidos" / "login_ok.wav"
      ONION = ASSETS / "sonidos" / "onion.wav"
      PNX = ASSETS / "sonidos" / "pnx.wav"
      SALIR = ASSETS / "sonidos" / "salir.wav"
      VPN = ASSETS / "sonidos" / "vpn.wav"
      XNX = ASSETS / "sonidos" / "xnx.wav"
      
class Trinity:
      AVATAR = ASSETS / "images" / "trinityox" / "tnx" / "avatar.png"
      BANNER_WOLF = ASSETS / "images" / "trinityox" / "tnx"/ "bnr_wolf.png"
      WOLF_AVATAR = ASSETS / "images" / "trinityox" / "tnx"/ "wolf_avatar.png"

class PrimeNodex:
      IA_PNX = ASSETS / "images" / "trinityox" / "pnx" / "pnx.png"
      BANNER_PNX = ASSETS / "images" / "trinityox" / "pnx" / "bnr_pnx.png"
      WOLF_PNX = ASSETS / "images" / "trinityox" / "pnx" /"wolf_pnx.png"
      MAIN_PNX = ASSETS / "images" / "trinityox" / "pnx" / "main_pnx.svg"

class Xentinelx:
      IA_XNX = ASSETS / "images" / "trinityox" / "xnx" / "xnx.png"
      BANNER_XNX = ASSETS / "images" / "trinityox" / "xnx" / "bnr_xnx.png"
      WOLF_XNX = ASSETS / "images" / "trinityox" / "xnx" / "wolf_xnx.png"
      MAIN_XNX = ASSETS / "images" / "trinityox" / "xnx" /  "main_xnx.svg"

class Cypherx:
      IA_CPX = ASSETS / "images" / "trinityox" / "xnx" / "cpx" / "cpx.png"
      BANNER_CPX = ASSETS / "images" / "trinityox" / "xnx" / "cpx" / "bnr_cpx.png "
      WOLF_CPX = ASSETS / "images" / "trinityox" / "xnx" / "cpx" / "wolf_cpx.png"
      MAIN_CPX = ASSETS / "images" / "trinityox" / "xnx" / "cpx" /  "main_cpx.svg"

class Database:
      USERS = ROOT_DIR / "db" / "users.db"
      NODES = ROOT_DIR / "db" / "authorized_nodes.txt"
      BSL = ROOT_DIR / "db" / "bigshadow.db"

class Logs:
      AUTH = ROOT_DIR / "logs" / "auth.log"
      SYSTEM = ROOT_DIR / "logs" / "scs_system.log"
      AUDIT = ROOT_DIR / "logs" / "scs_audit.log"

class Scripts:
# Scripts activos (nomenclatura 2026-12-20). Los stubs
# core_security/net_monitor viven en TrinityOX/quarantine/.
      PNX_ANALYZE_SYSTEM = ROOT_DIR / "TrinityOX" / "pnx" / "scs_pnx_analyze_system.sh"
      XNX_CHECK_CPU = ROOT_DIR / "TrinityOX" / "xnx" / "neural_net" / "scs_xnx_check_cpu.sh"
      XNX_CHECK_RAM = ROOT_DIR / "TrinityOX" / "xnx" / "neural_net" / "scs_xnx_check_ram.sh"
      XNX_CHECK_INTRUSIONS = ROOT_DIR / "TrinityOX" / "xnx" / "neural_net" / "scs_xnx_check_intrusions.sh"
      XNX_ONION_SENSOR = ROOT_DIR / "TrinityOX" / "xnx" / "sentinel_watch" / "scs_xnx_onion_sensor.py"
      CPX_GUARD = ROOT_DIR / "TrinityOX" / "cpx" / "scs_cpx_guard.sh"
      UTIL_DECK = ROOT_DIR / "TrinityOX" / "util_deck"
      LAB = ROOT_DIR / "TrinityOX" / "lab"
      USB_FORGE = UTIL_DECK / "scs_usb_forge.sh"
      SIPHON = UTIL_DECK / "scs_siphon.sh"

class Config:
# ... Para futuros archivos de configuración estilo JSON o YAML ...
      THEMES = ROOT_DIR / "config" / "themes.json"
      SETTINGS = ROOT_DIR / "config" / "settings.py"

class Data:
      PHRASES = ROOT_DIR / "data" / "phrases.json"
      NETWORK_TIPS = ROOT_DIR / "data" / "network_tips.json"
      USERS_DB = ROOT_DIR / "data" / "users.json"