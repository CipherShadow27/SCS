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
    "VERDE" = "#00ff00",
    "MORADO" = "#c86bff",
    "ROJO" = "#ff3b30",
    "GRIS" = "#aaaaaa",
    "FONDO" = "#0a0a0a",
}

_GUARDIA = {
    "PrimeNodeX": {
        "encabezado": "TURNO MATUTINO \u00b7 PRIMENODEX AL MANDO",
        "dock": "\u25a0 ROOT // ZONAS",
        "sistema": "PULSO // HARDWARE",
        "red": "T\u00daNEL // {iface}",
        "tarjetas": {
            "pnx": ("\u25cf AL MANDO // MODO MENTOR",
                    "PROTEGIENDO \u00b7 SIN FILTROS"),
            "xnx": ("DESCANSANDO // TURNO VESPERTINO",
                    ""),
            "cpx": ("EN CUARTEL // GUARDIA NOCTURNA",
                    ""),
        },
    },
    "XentinelX": {
        "encabezado": "TURNO VESPERTINO \u00b7 XENTINELX VIGILANDO",
        "dock": "\u25a0 RED // SECTORES",
        "sistema": "LATIDO // INTRUSOS",
        "red": "SE\u00d1AL // SUSURROS",
        "tarjetas": {
            "pnx": ("FUERA DE L\u00cdNEA // NOS VEMOS MA\u00d1ANA",
                    ""),
            "xnx": ("\u25cf OBSERV\u00c1NDOTE // LECTURA PROFUNDA",
                    "BUSCANDO INFILTRADOS \u00b7 \u00bfOCULTAS ALGO?"),
            "cpx": ("EN ACECHO // DEMASIADO SERIO A\u00daN",
                    ""),
        },
    },
    "CypherX": {
        "encabezado": "TURNO NOCTURNO \u00b7 CYPHERX EN GUARDIA",
        "dock": "\u25a0 CMD // VECTORES",
        "sistema": "SYS // CARGA_CR\u00cdTICA",
        "red": "UPLINK // {iface}",
        "tarjetas": {
            "pnx": ("OFFLINE // STANDBY",
                    ""),
            "xnx": ("OFFLINE // STANDBY",
                    ""),
            "cpx": ("\u25cf EN GUARDIA // PER\u00cdMETRO SELLADO",
                    "EJECUCI\u00d3N AUT\u00d3NOMA \u00b7 CERO TOLERANCIA"),
        },
    },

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
