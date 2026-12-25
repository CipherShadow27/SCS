"""
============================================================
 BIGSHADOW LABS | Shadow Core Security
------------------------------------------------------------
 Module:  CypherX Engine
 Version: 0.1.0-beta "Genesis"
------------------------------------------------------------
 @Author:     CypherWolf
 @Module:     .py
 @Description: 
 ============================================================
"""

from datetime import datetime

TURNOS = {
    "MATUTINO": {
        "color": "#10B981",
        "hover": "#059669",
        "scan": "#0B1D16",
        "agente": "PrimeNodeX",
        "subtitulo": "TURNO MATUTINO  ● EN GUARDIA // PERÍMETRO ACTIVO",
    },
    "VESPERTINO": {
        "color": "#C86BFF",
        "hover": "#7C3AED",
        "scan": "#170F2B",
        "agente": "XentinelX",
        "subtitulo": "TURNO VESPERTINO  ● VIGILANCIA // ESCANEO CONTINUO",
    },
    "NOCTURNO": {
        "color": "#EF4444",
        "hover": "#DC2626",
        "scan": "#210B0B",
        "agente": "CypherX",
        "subtitulo": "TURNO NOCTURNO  ● EN GUARDIA // PERÍMETRO SELLADO",
    },
}

COLORES_AGENTES = {
    "PrimeNodeX": "#10B981",
    "XentinelX": "#8B5CF6",
    "CypherX": "#EF4444",
}

MENSAJES_LOG = [
    ("CypherX", "Perímetro sellado. Sin anomalías externas."),
    ("PrimeNodeX", "No busques permiso, busca la vulnerabilidad."),
    ("XentinelX", "Escaneando entorno y tráfico entrante..."),
    ("CypherX", "Reportando estado. Ninguna brecha detectada."),
    ("PrimeNodeX", "La lógica mantiene los muros en pie."),
]

def obtener_turno_actual():
  hora = datetime.now().hour
  if 6 <= hora < 12:
    return "MATUTINO"
  elif 12 <= hora < 19:
    return "VESPERTINO"
  return "NOCTURNO"
