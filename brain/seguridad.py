# brain/seguridad.py — CPX Fase 1a: solo aviso, nunca actúa
#
# Idea del usuario 2026-12-06: empezar CPX ya, en Fase 1, para
# detectar conflictos ahora, cuando no hay códigos que romper.
# Por eso esta primera versión SOLO AVISA, no bloquea nada,
# no cierra puertos, no toca firewall ni TOR.
#
# Qué revisa, cada 5 min, sin sudo, sin red externa:
#   1. TOR en 127.0.0.1:9050 — si no responde, avisa CPX
#   2. Privoxy en 127.0.0.1:8118 — si no responde, avisa CPX
#   3. UFW activo — si `ufw status` dice inactivo, avisa CPX
#
# Riesgo alto con acción inmediata (ping/escaneo, puerto no
# autorizado, fuga, .onion no autorizado) queda para Fase 2,
# cuando se defina exactamente qué acción toma CPX.

import socket
import subprocess


def _puerto_abierto(puerto, host="127.0.0.1", timeout=1.0):
    try:
        with socket.create_connection((host, puerto), timeout=timeout):
            return True
    except Exception:
        return False


def _ufw_activo():
    try:
        out = subprocess.run(
            ["ufw", "status"], capture_output=True, text=True, timeout=3)
        return "Status: active" in out.stdout
    except Exception:
        return None  # no se pudo saber, no avisar por eso


def revisar_seguridad_basica():
    """Devuelve una lista de problemas, o [] si todo está bien.
    Cada problema es (tipo, mensaje corto)."""
    problemas = []
    if not _puerto_abierto(9050):
        problemas.append(("seguridad",
            "TOR no responde en 127.0.0.1:9050. Canal sombra caído."))
    if not _puerto_abierto(8118):
        problemas.append(("seguridad",
            "Privoxy no responde en 127.0.0.1:8118. Proxy caído."))
    ufw = _ufw_activo()
    if ufw is False:
        problemas.append(("seguridad",
            "UFW inactivo. Firewall apagado en red compartida."))
    return problemas
