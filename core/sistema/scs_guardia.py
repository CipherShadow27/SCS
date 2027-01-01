"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  TrinityOX Engine
 Version: 0.2.5-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     scs_guardia.py
 @Description: Unica fuente de guardia: paleta Trinity,
               turnos, textos de login y de Genesis.
               Absorbe config_turnos y theme_manager.
============================================================
"""

import os
from datetime import datetime

# --- Paleta canonica: activo / reposo / fondo por IA ---
PALETA = {
    "pnx": {"nombre": "PrimeNodeX", "activo": "#4DFF88", "reposo": "#10B981",
            "fondo": "#0B1D16", "hover": "#00CC00"},
    "xnx": {"nombre": "XentinelX", "activo": "#C86BFF", "reposo": "#8B5CF6",
            "fondo": "#170F2B", "hover": "#A64DFF"},
    "cpx": {"nombre": "CypherX", "activo": "#E61938", "reposo": "#EF4444",
            "fondo": "#210B0B", "hover": "#D92C22"},
}
NEUTROS = {
    "fondo": "#070709", "panel": "#0C0D12", "texto": "#E8E8E8",
    "gris": "#94A3B8", "ambar": "#FFB020", "cian_cerberus": "#00F0FF",
}
VERDE = PALETA["pnx"]["activo"]
MORADO = PALETA["xnx"]["activo"]
ROJO = PALETA["cpx"]["activo"]
GRIS = NEUTROS["gris"]
FONDO = NEUTROS["fondo"]
COLORES_AGENTES = {v["nombre"]: v["activo"] for v in PALETA.values()}

# --- Turnos: 6-12 PNX, 12-19 XNX, 19-6 CPX ---
TURNOS = {
    "MATUTINO": {"clave": "pnx", "agente": "PrimeNodeX",
                 "color": PALETA["pnx"]["activo"], "hover": PALETA["pnx"]["hover"],
                 "scan": PALETA["pnx"]["fondo"],
                 "subtitulo": "TURNO MATUTINO  ● EN GUARDIA // PERÍMETRO ACTIVO"},
    "VESPERTINO": {"clave": "xnx", "agente": "XentinelX",
                   "color": PALETA["xnx"]["activo"], "hover": PALETA["xnx"]["hover"],
                   "scan": PALETA["xnx"]["fondo"],
                   "subtitulo": "TURNO VESPERTINO  ● VIGILANCIA // ESCANEO CONTINUO"},
    "NOCTURNO": {"clave": "cpx", "agente": "CypherX",
                 "color": PALETA["cpx"]["activo"], "hover": PALETA["cpx"]["hover"],
                 "scan": PALETA["cpx"]["fondo"],
                 "subtitulo": "TURNO NOCTURNO  ● EN GUARDIA // PERÍMETRO SELLADO"},
}

# --- Textos de guardia en login ---
GUARDIA_LOGIN = {
    "pnx": {
        "nombre": "PrimeNodeX", "color": VERDE, "hover": "#00cc00",
        "turno": "TURNO MATUTINO",
        "estado": "● AL MANDO // MODO MENTOR",
        "saludo": "Buenos días. Yo llevo el plan.",
        "subfrase": "Identifícate y entramos al núcleo, paso a paso.",
        "usuario": "OPERADOR · USUARIO",
        "placeholder": "¿Quién entra a la manada?",
        "password": "CLAVE DE ACCESO · CONTRASEÑA",
        "boton": "[ EJECUTAR ] · INGRESAR",
        "pie": "SISTEMA SEGURO · PLAN LISTO",
        "frase": "> PrimeNodeX: Buenos días. Yo llevo el plan.",
        "tag": "verde",
        "error": "No entró. Revisa tus datos; lo intentamos otra vez.",
    },
    "xnx": {
        "nombre": "XentinelX", "color": MORADO, "hover": "#a64dff",
        "turno": "TURNO VESPERTINO",
        "estado": "● OBSERVÁNDOTE // LECTURA PROFUNDA",
        "saludo": "Te estaba esperando.",
        "subfrase": "Deja tu rastro... solo el que tú autorices.",
        "usuario": "IDENTIDAD · USUARIO",
        "placeholder": "Deja tu rastro en la red...",
        "password": "SECRETO · CONTRASEÑA",
        "boton": "[ TRANSMITE ] · INGRESAR",
        "pie": "ENLACE VIGILADO · SIN RASTRO EXTRA",
        "frase": "> XentinelX: Te estaba esperando.",
        "tag": "morado",
        "error": "Ese rastro no coincide. Revisa tus datos.",
    },
    "cpx": {
        "nombre": "CypherX", "color": ROJO, "hover": "#d92c22",
        "turno": "TURNO NOCTURNO",
        "estado": "● EN GUARDIA // PERÍMETRO SELLADO",
        "saludo": "Perímetro sellado.",
        "subfrase": "Identifícate. Sin excepciones.",
        "usuario": "CREDENCIAL · USUARIO",
        "placeholder": "Identifícate",
        "password": "CLAVE · CONTRASEÑA",
        "boton": "[ VERIFICAR ] · INGRESAR",
        "pie": "ACCESO RESTRINGIDO · REGISTRO ACTIVO",
        "frase": "> CypherX: Perímetro sellado.",
        "tag": "rojo",
        "error": "Acceso denegado. Credenciales no válidas.",
    },
}

# --- Textos de guardia en Genesis/dashboard ---
GUARDIA_GENESIS = {
    "PrimeNodeX": {
        "encabezado": "TURNO MATUTINO · PRIMENODEX AL MANDO",
        "dock": "■ ROOT // ZONAS", "sistema": "PULSO // HARDWARE",
        "red": "TÚNEL // {iface}",
        "tarjetas": {
            "pnx": ("● AL MANDO // MODO MENTOR", "PROTEGIENDO · SIN FILTROS"),
            "xnx": ("DESCANSANDO // TURNO VESPERTINO", ""),
            "cpx": ("EN CUARTEL // GUARDIA NOCTURNA", ""),
        },
    },
    "XentinelX": {
        "encabezado": "TURNO VESPERTINO · XENTINELX VIGILANDO",
        "dock": "■ RED // SECTORES", "sistema": "LATIDO // INTRUSOS",
        "red": "SEÑAL // SUSURROS",
        "tarjetas": {
            "pnx": ("FUERA DE LÍNEA // NOS VEMOS MAÑANA", ""),
            "xnx": ("● OBSERVÁNDOTE // LECTURA PROFUNDA",
                    "BUSCANDO INFILTRADOS · ¿OCULTAS ALGO?"),
            "cpx": ("EN ACECHO // DEMASIADO SERIO AÚN", ""),
        },
    },
    "CypherX": {
        "encabezado": "TURNO NOCTURNO · CYPHERX EN GUARDIA",
        "dock": "■ CMD // VECTORES", "sistema": "SYS // CARGA_CRÍTICA",
        "red": "UPLINK // {iface}",
        "tarjetas": {
            "pnx": ("OFFLINE // STANDBY", ""),
            "xnx": ("OFFLINE // STANDBY", ""),
            "cpx": ("● EN GUARDIA // PERÍMETRO SELLADO",
                    "EJECUCIÓN AUTÓNOMA · CERO TOLERANCIA"),
        },
    },
}
_GUARDIA = GUARDIA_GENESIS

MENSAJES_LOG = [
    ("CypherX", "Perímetro sellado. Sin anomalías externas."),
    ("PrimeNodeX", "No busques permiso, busca la vulnerabilidad."),
    ("XentinelX", "Escaneando entorno y tráfico entrante..."),
    ("CypherX", "Reportando estado. Ninguna brecha detectada."),
    ("PrimeNodeX", "La lógica mantiene los muros en pie."),
]


def obtener_turno_actual() -> str:
    forzado = os.getenv("SCS_TURNO_PRUEBA", "").strip().upper()
    if forzado in TURNOS:
        return forzado
    hora = datetime.now().hour
    if 6 <= hora < 12:
        return "MATUTINO"
    if 12 <= hora < 19:
        return "VESPERTINO"
    return "NOCTURNO"


def guardia_actual() -> dict:
    """Turno + paleta + textos login/genesis de la IA en guardia."""
    turno = obtener_turno_actual()
    datos = TURNOS[turno]
    clave = datos["clave"]
    return {
        "turno": turno, "clave": clave, "nombre": datos["agente"],
        "paleta": PALETA[clave], "login": GUARDIA_LOGIN[clave],
        "genesis": GUARDIA_GENESIS[datos["agente"]],
        "color": datos["color"], "hover": datos["hover"], "scan": datos["scan"],
        "subtitulo": datos["subtitulo"],
    }


def color_ia(clave: str, estado: str = "activo") -> str:
    return PALETA[clave][estado]


class ThemeManager:
    """Compatibilidad: lo que theme_manager leia del JSON, ahora de la paleta."""
    _LAYOUT = {"sidebar_width": 180, "footer_height": 28}

    @classmethod
    def get_layout(cls, key):
        return cls._LAYOUT.get(key)

    @classmethod
    def get_color(cls, key):
        return NEUTROS.get(key)

    @classmethod
    def get_ai_color(cls, ai_key, attribute="primary"):
        clave = {"primenodex": "pnx", "xentinelx": "xnx", "cypherx": "cpx"}.get(
            str(ai_key).lower(), str(ai_key).lower())
        estado = {"primary": "activo", "secondary": "reposo", "background": "fondo"}.get(
            attribute, attribute)
        return PALETA.get(clave, {}).get(estado)

    @classmethod
    def get_ai_profile(cls, ai_key):
        clave = {"primenodex": "pnx", "xentinelx": "xnx", "cypherx": "cpx"}.get(
            str(ai_key).lower(), str(ai_key).lower())
        return PALETA.get(clave, {})

    @classmethod
    def get_status_color(cls, status_key):
        return {"idle": NEUTROS["gris"], "processing": NEUTROS["ambar"],
                "alert": ROJO, "offline": NEUTROS["gris"]}.get(status_key)

    @classmethod
    def get_dimension(cls, key):
        return {"border_radius": 8, "padding_standard": 12}.get(key)

    @classmethod
    def get_font(cls, key):
        return None
