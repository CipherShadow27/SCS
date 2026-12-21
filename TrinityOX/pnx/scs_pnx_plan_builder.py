#!/usr/bin/env python3
# ============================================================
#  Archivo:     scs_plan_builder_primenodex.py
#  Descripción: orquestador lógico de PrimeNodeX. Consolida la
#               telemetría de XentinelX y CypherX, evalúa riesgo
#               global y construye el plan de acción defensivo.
#  Autor:       CypherWolf
#  BigShadow Labs — proyecto SCS
#  Ruta:        SCS/TrinityOX/pnx/scs_plan_builder_primenodex.py
# ============================================================

import os
import re
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime

# Rutas base del proyecto SCS
BASE_SCS = Path(__file__).resolve().parent.parent
XNX_DIR = BASE_SCS / "xnx"
CPX_DIR = BASE_SCS / "cpx"

# Sensores pasivos/rápidos a consolidar (ordenados por bajo impacto en RAM)
SENSORES = [
    {
        "agente": "XentinelX",
        "nombre": "Sensor .onion",
        "cmd": ["python3", str(XNX_DIR / "scs_sensor_onion_xentinelx.py")],
        "timeout": 65
    },
    {
        "agente": "XentinelX",
        "nombre": "Huella e Intrusiones LAN",
        "cmd": ["bash", str(XNX_DIR / "scs_check_intrusions_xentinelx.sh")],
        "timeout": 20
    },
    {
        "agente": "XentinelX",
        "nombre": "Exposición Externa y Tor",
        "cmd": ["bash", str(XNX_DIR / "scs_check_exposure_xentinelx.sh")],
        "timeout": 25
    },
    {
        "agente": "CypherX",
        "nombre": "Vigilancia Beacons / C2",
        "cmd": ["bash", str(CPX_DIR / "scs_beacon_watch_cypherx.sh")],
        "timeout": 20
    },
    {
        "agente": "CypherX",
        "nombre": "Postura y Hardening",
        "cmd": ["bash", str(CPX_DIR / "scs_hardening_audit_cypherx.sh")],
        "timeout": 15
    }
]

ANSI_RE = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')

def limpiar_ansi(texto: str) -> str:
    return ANSI_RE.sub('', texto)

def ejecutar_sensor(sensor: dict) -> dict:
    ruta_script = Path(sensor["cmd"][1])
    if not ruta_script.is_file():
        return {
            "agente": sensor["agente"],
            "nombre": sensor["nombre"],
            "estado": "OMITIDO",
            "alertas": [f"Script no encontrado: {ruta_script.name}"],
            "acciones_sugeridas": []
        }

    try:
        res = subprocess.run(
            sensor["cmd"],
            capture_output=True,
            text=True,
            timeout=sensor["timeout"]
        )
        salida_limpia = limpiar_ansi(res.stdout + "\n" + res.stderr)
    except subprocess.TimeoutExpired:
        return {
            "agente": sensor["agente"],
            "nombre": sensor["nombre"],
            "estado": "TIMEOUT",
            "alertas": [f"Tiempo agotado ({sensor['timeout']}s) ejecutando {ruta_script.name}"],
            "acciones_sugeridas": ["Revisar carga de CPU/red y ejecutar el módulo de forma aislada."]
        }
    except Exception as e:
        return {
            "agente": sensor["agente"],
            "nombre": sensor["nombre"],
            "estado": "ERROR",
            "alertas": [f"Fallo de ejecución: {e}"],
            "acciones_sugeridas": []
        }

    alertas = []
    acciones = []
    score_hardening = None

    for linea in salida_limpia.splitlines():
        l_strip = linea.strip()
        if not l_strip:
            continue

        # Ignorar encabezados informativos de los sensores
        if "Buscando sniffers o interfaces" in l_strip:
            continue

        # Detectar únicamente alertas reales emitidas por scs_lib.sh o hallazgos confirmados
        if any(tag in l_strip for tag in ["[!!]", "🚨", "⚠️", "PUERTO ATÍPICO", "Dispositivo NUEVO", "promiscuo detectada", "Intrusión detectada"]):
            if not l_strip.startswith("[!!] XentinelX detectó") and not l_strip.startswith("[!!] CypherX encontró"):
                alertas.append(l_strip)

        # Extraer puntaje de hardening si existe
        m_score = re.search(r'Hardening Score\):\s*(\d+)/100', l_strip)
        if m_score:
            score_hardening = int(m_score.group(1))

    # Mapear alertas detectadas a pasos concretos de remediación
    texto_unido = " ".join(alertas).lower()
    if "ufw inactivo" in texto_unido:
        acciones.append("Activar el firewall local de inmediato: sudo ufw enable")
    if "puertos tcp expuestos" in texto_unido:
        acciones.append("Auditar servicios escuchando en 0.0.0.0 con 'sudo ss -tlnp' y restringir a 127.0.0.1.")
    if "servicios systemd en estado fallido" in texto_unido:
        acciones.append("Revisar unidades fallidas con 'systemctl --failed' y limpiar servicios residuales.")
    if "puerto atípico" in texto_unido:
        acciones.append("Inspeccionar el PID asociado a la conexión saliente atípica y bloquear IP destino si no es legítima.")
    if "dispositivo nuevo" in texto_unido:
        acciones.append("Verificar en el router la dirección MAC nueva detectada en la red local.")
    if "tor no enruta" in texto_unido:
        acciones.append("Reiniciar el servicio Tor ('sudo systemctl restart tor') antes de realizar consultas sensibles.")
    if ".onion" in texto_unido and "desconocidas" not in texto_unido:
        acciones.append("Revisar los archivos o procesos marcados por el sensor .onion y verificar persistencia.")

    estado = "ALERTA" if alertas else "OK"
    resultado = {
        "agente": sensor["agente"],
        "nombre": sensor["nombre"],
        "estado": estado,
        "alertas": list(dict.fromkeys(alertas)),
        "acciones_sugeridas": list(dict.fromkeys(acciones))
    }
    if score_hardening is not None:
        resultado["hardening_score"] = score_hardening

    return resultado

def main() -> int:
    modo_json = "--json" in sys.argv
    resultados = []
    alertas_globales = []
    plan_accion = []
    hardening_final = None

    if not modo_json:
        print("=== BIGSHADOW LABS | PrimeNodeX | scs_plan_builder_primenodex.py ===")
        print("        ╔══════════════════════════════════════════════════╗")
        print("        ║    PrimeNodeX – Arquitectura y Plan de Acción    ║")
        print("        ╚══════════════════════════════════════════════════╝\n")
        print("[..] Consolidando telemetría de XentinelX y CypherX (ejecución secuencial)...")

    for sensor in SENSORES:
        if not modo_json:
            print(f"     -> Consultando [{sensor['agente']}] {sensor['nombre']}...", flush=True)
        res = ejecutar_sensor(sensor)
        resultados.append(res)
        alertas_globales.extend(res["alertas"])
        plan_accion.extend(res["acciones_sugeridas"])
        if "hardening_score" in res:
            hardening_final = res["hardening_score"]

    # Eliminar duplicados manteniendo el orden de prioridad
    alertas_globales = list(dict.fromkeys(alertas_globales))
    plan_accion = list(dict.fromkeys(plan_accion))

    if not plan_accion:
        plan_accion.append("Mantener monitoreo pasivo; no se requieren acciones correctivas inmediatas.")

    nivel_riesgo = "ALTO" if len(alertas_globales) >= 3 else ("MEDIO" if alertas_globales else "BAJO")

    consolidado = {
        "modulo": "PrimeNodeX",
        "script": "scs_plan_builder_primenodex.py",
        "timestamp": datetime.now().isoformat(),
        "nivel_riesgo_global": nivel_riesgo,
        "hardening_score": hardening_final if hardening_final is not None else "N/A",
        "total_alertas": len(alertas_globales),
        "alertas_consolidadas": alertas_globales,
        "plan_de_accion": plan_accion,
        "detalle_modulos": resultados
    }

    if modo_json:
        print(json.dumps(consolidado, indent=2, ensure_ascii=False))
    else:
        print("\n------------------------------------------------------------")
        print(f" ESTADO GLOBAL DEL SISTEMA | RIESGO: {nivel_riesgo} | HARDENING: {consolidado['hardening_score']}/100")
        print("------------------------------------------------------------")

        if alertas_globales:
            print("\n HALLAZGOS CONSOLIDADOS (XNX + CPX):")
            for idx, al in enumerate(alertas_globales, 1):
                print(f"   {idx}. {al}")
        else:
            print("\n SIN HALLAZGOS CRÍTICOS: Todos los sensores reportan normalidad.")

        print("\n PLAN DE ACCIÓN RECOMENDADO (PrimeNodeX):")
        for paso, acc in enumerate(plan_accion, 1):
            print(f"   [Paso {paso}] {acc}")

        print("\nFIN: OK")

    return 1 if nivel_riesgo == "ALTO" else 0

if __name__ == "__main__":
    sys.exit(main())
