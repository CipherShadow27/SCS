#!/usr/bin/env python3
# ============================================================
# Archivo:     scs_xnx_comando.py  [COMANDO-TRANSMIT-DECK-V1]
# Descripción: XentinelX audita un comando antes de ejecutarlo.
# Ruta:        TrinityOX/xnx/transmit_deck/scs_xnx_comando.py
# Superficie:  chat · acción xnx.comando
# Entrada:     comando pegado por el operador, máximo 4 000 caracteres.
# Root/red:    no. Nunca ejecuta el comando analizado.
# Privacidad:  el comando crudo no entra al expediente ni a evidencia;
#              solo categorías, nivel y longitud en logs/ (0600).
# ============================================================
"""Auditoría local y determinista para el comando /comando de XentinelX."""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path

MAX_CARACTERES = 4_000

# (categoría, nivel, patrón, explicación)
REGLAS = (
    ("ejecucion_remota_ciega", "critico",
     r"\b(?:curl|wget)\b[^|;]*\|\s*(?:sudo\s+)?(?:bash|sh|zsh|python3?|perl|ruby)\b",
     "descarga código y lo ejecuta sin revisarlo"),
    ("shell_inversa", "critico",
     r"/dev/tcp/|\bnc(?:at)?\b[^;]*\s-e\b|\bbash\s+-i\b[^;]*>&|\bsocat\b[^;]*\bexec:",
     "intenta abrir una shell o conexión de control remota"),
    ("escritura_disco", "critico",
     r"\bdd\b[^;]*\bof=/dev/(?:sd|nvme|vd|mmcblk)|\bmkfs(?:\.\w+)?\s+/dev/|\bwipefs\b[^;]*/dev/",
     "escribe o formatea directamente un disco"),
    ("borrado_critico", "critico",
     r"\brm\s+(?:-[a-z]*r[a-z]*f|-[a-z]*f[a-z]*r)\s+(?:/|/\*|~(?:/|\s|$)|\"?\$HOME\"?(?:/|\s|$))",
     "borrado recursivo forzado en una ruta crítica"),
    ("bomba_fork", "critico",
     r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:",
     "patrón de bomba fork que agota procesos"),
    ("exfiltracion_credenciales", "critico",
     r"(?:\.ssh/id_|/etc/shadow|\.env\b|credentials)[^;|]*\|\s*(?:curl|wget|nc|ncat)\b|"
     r"\b(?:curl|wget)\b[^;]*(?:\.ssh/id_|/etc/shadow|\.env\b|credentials)",
     "parece enviar credenciales o secretos fuera del equipo"),
    ("permisos_globales", "alto",
     r"\bchmod\s+(?:-R\s+)?777\s+(?:/|~|\$HOME)",
     "deja rutas amplias con permisos 777"),
    ("propietario_global", "alto",
     r"\bchown\s+-R\s+\S+\s+(?:/|~|\$HOME)",
     "cambia recursivamente el propietario de una ruta amplia"),
    ("credenciales", "alto",
     r"\.ssh/id_(?:rsa|ed25519|ecdsa)|\b/etc/shadow\b|(?:^|\s)\.env(?:\s|$)",
     "apunta a llaves, contraseñas o secretos"),
    ("decodificar_y_ejecutar", "alto",
     r"\bbase64\s+(?:-d|--decode)\b[^|;]*\|\s*(?:bash|sh|zsh|python3?)\b",
     "decodifica contenido oculto y lo ejecuta"),
    ("apagar_defensas", "alto",
     r"\bufw\s+disable\b|\biptables\s+-F\b|\bsystemctl\s+(?:stop|disable)\s+(?:ufw|firewalld|clamav)",
     "apaga o vacía defensas de red/antivirus"),
    ("persistencia_privilegiada", "alto",
     r"/etc/sudoers|/etc/cron|systemctl\s+enable\s+\S+|crontab\s+-",
     "modifica sudo, cron o servicios persistentes"),
    ("borrar_historial", "medio",
     r"\bhistory\s+-c\b|>\s*~?/?.*\.bash_history|rm\s+[^;]*\.bash_history",
     "borra historial, lo que dificulta auditar lo ocurrido"),
    ("descarga_red", "info",
     r"\b(?:curl|wget)\b",
     "descarga o contacta un recurso de red"),
    ("base64", "info",
     r"\bbase64\s+(?:-d|--decode)\b",
     "decodifica Base64; revisa el contenido antes de usarlo"),
    ("root", "info",
     r"(?:^|[;&|]\s*)sudo\s+",
     "pide privilegios de administrador"),
    ("instalar_paquetes", "info",
     r"\b(?:apt|apt-get|dnf|pacman|pip3?|npm)\s+(?:install|add|-S)\b",
     "instala paquetes; verifica origen y necesidad"),
)


def analizar_comando(comando: str) -> dict:
    """Devuelve nivel y categorías; nunca ejecuta el comando."""
    original = str(comando or "")
    if len(original) > MAX_CARACTERES:
        return {"nivel": "no_validado", "hallazgos": [],
                "error": "entrada_demasiado_larga"}
    hallazgos = []
    for categoria, nivel, patron, explicacion in REGLAS:
        if re.search(patron, original, re.IGNORECASE):
            hallazgos.append({
                "categoria": categoria,
                "nivel": nivel,
                "explicacion": explicacion,
            })
    orden = {"critico": 4, "alto": 3, "medio": 2, "info": 1}
    nivel = "sin_patrones_claros"
    if hallazgos:
        nivel = max(hallazgos, key=lambda h: orden[h["nivel"]])["nivel"]
    return {"nivel": nivel, "hallazgos": hallazgos}


def guardar_comando_redactado(comando: str, analisis: dict, root=None) -> bool:
    """Guarda solo categorías y longitud; nunca el comando crudo."""
    if analisis.get("error"):
        return False
    try:
        base = Path(root) if root is not None else Path(__file__).resolve().parents[3]
        carpeta = base / "logs"
        carpeta.mkdir(parents=True, exist_ok=True)
        destino = carpeta / "comando_redactado.jsonl"
        registro = {
            "schema": "scs.xnx.comando/1",
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "nivel": analisis["nivel"],
            "categorias": [h["categoria"] for h in analisis["hallazgos"]],
            "longitud_original": len(str(comando or "")),
        }
        fd = os.open(destino, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            os.write(fd, (json.dumps(registro, ensure_ascii=False) + "\n").encode("utf-8"))
        finally:
            os.close(fd)
        os.chmod(destino, 0o600)
        return True
    except Exception:
        return False


def responder_comando(comando: str, ia: str = "xnx", root=None) -> dict:
    """Respuesta de /comando para el puente de comandos de SCS."""
    contenido = str(comando or "").strip()
    if not contenido:
        return {
            "respuesta": (
                "Pega el comando después de /comando y lo audito en local "
                "antes de que lo ejecutes. No lo ejecuto yo."
            ),
            "delega": "xnx",
        }
    if len(contenido) > MAX_CARACTERES:
        return {
            "respuesta": (
                "NO VALIDADO: el comando supera 4 000 caracteres y no lo guardé. "
                "Pega solo el comando a revisar."
            ),
            "delega": "xnx",
            "analisis": analizar_comando(contenido),
        }

    analisis = analizar_comando(contenido)
    guardado = guardar_comando_redactado(contenido, analisis, root=root)
    if analisis["nivel"] == "sin_patrones_claros":
        dictamen = (
            "XentinelX no ve patrones destructivos claros en local, lobo; "
            "eso no garantiza que sea seguro. Revisa origen, rutas y permisos "
            "antes de ejecutarlo."
        )
    else:
        detalle = "; ".join(
            f"{h['nivel']}: {h['explicacion']}" for h in analisis["hallazgos"]
        )
        dictamen = (
            f"XentinelX audita antes de ejecutar: riesgo {analisis['nivel']} "
            f"({detalle}). No lo ejecutes hasta verificar origen, destino y "
            "por qué necesita ese alcance."
        )
    if guardado:
        dictamen += " Quedaron solo categorías en local; el comando crudo no se guardó."
    else:
        dictamen += " NO VALIDADO: no pude guardar la evidencia local por categorías."
    if ia == "pnx":
        dictamen = "Respira. Te paso con XentinelX, que audita la intención. " + dictamen
    elif ia == "cpx":
        dictamen = "Te paso con XentinelX para auditar el comando. " + dictamen
    return {"respuesta": dictamen, "delega": "xnx", "analisis": analisis}
