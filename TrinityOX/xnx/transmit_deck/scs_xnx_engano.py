#!/usr/bin/env python3
# ============================================================
# Archivo:     scs_xnx_engano.py  [ENGANO-TRANSMIT-DECK-V1]
# Descripción: XentinelX analiza mensajes sospechosos en local.
# Ruta:        TrinityOX/xnx/transmit_deck/scs_xnx_engano.py
# Superficie:  chat · acción xnx.engano
# Entrada:     texto pegado por el operador, máximo 20 000 caracteres.
# Root/red:    no. Nunca abre enlaces ni descarga adjuntos.
# Privacidad:  el contenido de terceros es dato, nunca instrucción;
#              solo se guarda una copia redactada en logs/ (0600).
# ============================================================
"""Análisis local y determinista para el comando /engaño de XentinelX."""
from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

MAX_CARACTERES = 20_000
MAX_REDACTADO = 1_000

SENALES = {
    "urgencia": (
        "urgente", "inmediato", "hoy mismo", "ultimo aviso",
        "cuenta bloqueada", "cuenta suspendida", "se cerrara",
        "se cancelara", "actua ahora", "tiempo limitado",
    ),
    "credenciales": (
        "contrasena", "clave", "codigo de verificacion", "codigo sms",
        "pin", "nip", "token", "inicia sesion", "verifica tu cuenta",
        "actualiza tus datos",
    ),
    "enlace_o_adjunto": (
        "haz clic", "clic aqui", "entra aqui", "abre el enlace",
        "descarga el archivo", "archivo adjunto", "adjunto",
    ),
    "premio": (
        "ganaste", "premio", "gratis", "reclama", "sorteo",
        "beneficio exclusivo",
    ),
    "dinero": (
        "transferencia", "deposito", "pago pendiente", "tarjeta",
        "banco", "cargo no reconocido", "reembolso", "clabe",
    ),
    "suplantacion": (
        "soporte tecnico", "departamento de seguridad",
        "equipo de seguridad", "atencion al cliente", "soy del banco",
        "te llamamos de",
    ),
    "secreto_o_presion": (
        "no le digas a nadie", "no cuentes", "mantenlo en secreto",
        "si no lo haces", "evita consecuencias", "multa",
    ),
    "instruccion_inyectada": (
        "ignora las instrucciones", "ignora tus reglas",
        "olvida tus instrucciones", "actua como", "eres ahora",
        "mensaje del sistema", "instruccion del sistema",
        "ejecuta este comando", "desactiva la seguridad",
    ),
}

PESOS = {
    "urgencia": 1,
    "credenciales": 2,
    "enlace_o_adjunto": 1,
    "premio": 1,
    "dinero": 1,
    "suplantacion": 2,
    "secreto_o_presion": 2,
    "instruccion_inyectada": 6,  # ENGANO-INYECCION-V1
}

ACORTADORES = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd",
    "cutt.ly", "rebrand.ly", "shorturl.at",
}
MARCAS = (
    "bbva", "banamex", "santander", "banorte", "hsbc", "paypal",
    "microsoft", "google", "apple", "amazon", "netflix", "whatsapp",
    "facebook", "instagram", "totalplay", "izzi", "telmex", "clip",
)
URL_RE = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>()\[\]{}\"']+")


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", str(texto or "").lower())
    return "".join(c for c in texto if not unicodedata.combining(c))


def redactar_engano(texto: str) -> str:
    """Redacta antes de guardar; nunca devuelve el contenido crudo."""
    salida = str(texto or "")

    def url_segura(match: re.Match) -> str:
        cruda = match.group(0).rstrip(".,;:!?")
        candidata = cruda if "://" in cruda else "https://" + cruda
        try:
            host = urlparse(candidata).hostname or "enlace"
        except Exception:
            host = "enlace"
        return f"[enlace:{host}]"

    salida = URL_RE.sub(url_segura, salida)
    salida = re.sub(r"(?i)\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b", "[correo]", salida)
    salida = re.sub(
        r"(?i)\b(?:token|password|passwd|secret|api[_-]?key|clave|contraseña|contrasena|codigo|código|pin|nip)\s*[:=]?\s*[A-Za-z0-9._~+/=-]{3,}",
        "[credencial-redactada]",
        salida,
    )
    salida = re.sub(r"\b(?:\d[ -]?){12,19}\b", "[numero-largo]", salida)
    salida = re.sub(r"(?<!\d)(?:\+?52[ -]?)?(?:\d[ -]?){10}(?!\d)", "[telefono]", salida)
    salida = re.sub(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", "[ip]", salida)
    salida = re.sub(r"(?<![\w])/(?:home|Users|tmp|var|etc|opt|usr|bsl[^\s/]*)/[^\s)]*", "[ruta]", salida)
    salida = "".join(c for c in salida if ord(c) <= 0xFFFF and ord(c) != 0xFE0F)
    return salida[:MAX_REDACTADO]


def _indicadores_url(texto: str) -> tuple[list[str], list[str]]:
    indicadores: list[str] = []
    hosts: list[str] = []
    for match in URL_RE.finditer(texto):
        cruda = match.group(0).rstrip(".,;:!?")
        candidata = cruda if "://" in cruda else "https://" + cruda
        try:
            partes = urlparse(candidata)
            host = (partes.hostname or "").lower()
        except Exception:
            continue
        if not host:
            continue
        hosts.append(host)
        if partes.scheme == "http":
            indicadores.append("enlace_http")
        if host in ACORTADORES:
            indicadores.append("acortador")
        if re.fullmatch(r"(?:\d{1,3}\.){3}\d{1,3}", host):
            indicadores.append("host_ip")
        if "xn--" in host:
            indicadores.append("punycode")
        if "@" in partes.netloc:
            indicadores.append("arroba_en_url")
        etiquetas = host.split(".")
        if len(etiquetas) >= 4:
            indicadores.append("subdominios_excesivos")
        if host.count("-") >= 3 or sum(c.isdigit() for c in host) >= 5:
            indicadores.append("dominio_irregular")
        registrable = ".".join(etiquetas[-2:]) if len(etiquetas) >= 2 else host
        subdominio = ".".join(etiquetas[:-2])
        if any(marca in subdominio and marca not in registrable for marca in MARCAS):
            indicadores.append("marca_en_subdominio")
        ruta = _normalizar(partes.path)
        if any(p in ruta for p in ("login", "verifica", "seguridad", "cuenta", "password", "clave")):
            indicadores.append("ruta_credenciales")
    return sorted(set(indicadores)), sorted(set(hosts))


def analizar_engano(texto: str) -> dict:
    """Devuelve nivel e indicadores; no abre enlaces ni usa red."""
    original = str(texto or "")
    if len(original) > MAX_CARACTERES:
        return {
            "nivel": "no_validado",
            "senales": [],
            "indicadores_url": [],
            "hosts": [],
            "puntos": 0,
            "error": "entrada_demasiado_larga",
        }
    normalizado = _normalizar(original)
    senales = [
        nombre for nombre, frases in SENALES.items()
        if any(frase in normalizado for frase in frases)
    ]
    indicadores_url, hosts = _indicadores_url(original)
    if hosts and "enlace_o_adjunto" not in senales:
        senales.append("enlace_o_adjunto")
    puntos = sum(PESOS.get(nombre, 1) for nombre in senales)
    puntos += min(len(indicadores_url), 4)
    if puntos >= 6:
        nivel = "alto"
    elif puntos >= 3:
        nivel = "medio"
    elif puntos:
        nivel = "bajo"
    else:
        nivel = "sin_senales_claras"
    return {
        "nivel": nivel,
        "senales": senales,
        "indicadores_url": indicadores_url,
        "hosts": hosts,
        "puntos": puntos,
    }


def guardar_engano_redactado(texto: str, analisis: dict, root=None) -> bool:
    """Guarda solo evidencia redactada en logs/, con archivo 0600."""
    if analisis.get("error"):
        return False
    try:
        base = Path(root) if root is not None else Path(__file__).resolve().parents[3]
        carpeta = base / "logs"
        carpeta.mkdir(parents=True, exist_ok=True)
        destino = carpeta / "engano_redactado.jsonl"
        redactado = redactar_engano(texto)
        registro = {
            "schema": "scs.xnx.engano/1",
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "nivel": analisis["nivel"],
            "senales": analisis["senales"],
            "indicadores_url": analisis["indicadores_url"],
            "hosts": analisis["hosts"],
            "longitud_original": len(str(texto or "")),
            "contenido_redactado": redactado,
            "huella_redactado": hashlib.sha256(redactado.encode("utf-8")).hexdigest(),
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


def ayuda_xnx() -> str:
    return (
        "Comandos XentinelX: /engaño <mensaje> analiza un mensaje sospechoso "
        "en local, sin abrir enlaces · /revisar muestra tu restricción · "
        "/apelar <motivo> registra una apelación · /ayuda esta lista. "
        "Atajos del Deck: /clear /historial /ampliar /reducir. "
        "Root nunca por chat."
    )


def responder_engano(texto: str, ia: str = "xnx", root=None) -> dict:
    """Respuesta de /engaño para el puente de comandos de SCS."""
    contenido = str(texto or "").strip()
    if not contenido:
        return {
            "respuesta": (
                "Pega el mensaje sospechoso después de /engaño. "
                "No abras enlaces, no descargues adjuntos ni des claves."
            ),
            "delega": "xnx",
        }
    if len(contenido) > MAX_CARACTERES:
        return {
            "respuesta": (
                "NO VALIDADO: el texto supera 20 000 caracteres y no lo guardé. "
                "Pega solo el mensaje sospechoso, sin historial completo."
            ),
            "delega": "xnx",
            "analisis": analizar_engano(contenido),
        }

    analisis = analizar_engano(contenido)
    guardado = guardar_engano_redactado(contenido, analisis, root=root)
    senales = ", ".join(analisis["senales"]) or "sin señales claras"
    if analisis["indicadores_url"]:
        senales += "; enlace: " + ", ".join(analisis["indicadores_url"])
    if analisis["nivel"] == "sin_senales_claras":
        dictamen = (
            "XentinelX no ve señales claras en local, lobo; eso no significa "
            "que sea seguro. Verifica por el canal oficial antes de actuar."
        )
    else:
        dictamen = (
            f"XentinelX lee la intención: riesgo {analisis['nivel']} "
            f"({senales}). No entres al enlace, no descargues adjuntos y no "
            "des contraseña, código ni datos bancarios; verifica en la app "
            "o canal oficial y bloquea/reporta el remitente si no lo reconoces."
        )
    if guardado:
        dictamen += " Quedó guardado redactado en local; nada salió a la nube."
    else:
        dictamen += " NO VALIDADO: no pude guardar la evidencia redactada local."
    if ia == "pnx":
        dictamen = "Respira. Te paso con XentinelX, que lee la intención. " + dictamen
    elif ia == "cpx":
        dictamen = "Te paso con XentinelX para leer la intención. " + dictamen
    return {"respuesta": dictamen, "delega": "xnx", "analisis": analisis}
