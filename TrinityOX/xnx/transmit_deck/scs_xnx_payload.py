#!/usr/bin/env python3
# ============================================================
# Archivo:     scs_xnx_payload.py  [PAYLOAD-LOCAL-V1]
# Descripción: XentinelX inspecciona HTML/EML local sin ejecutarlo.
# Ruta:        TrinityOX/xnx/transmit_deck/scs_xnx_payload.py
# Superficie:  chat · acción xnx.payload
# Entrada:     ruta local HTML/EML, máximo 1 MiB leído.
# Root/red:    no. URLs no se abren ni se descargan.
# Privacidad:  conteos por categoría; sin ruta, título ni dominios.
# ============================================================
"""Inspección estática local para el comando /payload de XentinelX."""
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

MAX_BYTES = 1_048_576

PATRONES_JS = {
    "eval": r"\beval\s*\(",
    "atob": r"\batob\s*\(",
    "from_char_code": r"fromCharCode",
    "camara_microfono": r"getUserMedia|mediaDevices",
    "geolocalizacion": r"navigator\.geolocation",
    "redireccion_js": r"window\.location(?:\.href|\.replace)?\s*=",
    "document_write": r"document\.write\s*\(",
}


class _Inspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.formularios = 0
        self.formularios_externos = 0
        self.campos_password = 0
        self.pixeles_rastreo = 0
        self.scripts_externos = 0
        self.iframes = 0
        self.meta_refresh = 0
        self.dominios = set()

    def handle_starttag(self, tag, attrs):
        datos = dict(attrs)
        if tag == "form":
            self.formularios += 1
            accion = str(datos.get("action", "")).strip()
            if accion.lower().startswith(("http://", "https://", "//")):
                self.formularios_externos += 1
                self._dominio(accion)
        elif tag == "input" and str(datos.get("type", "")).lower() == "password":
            self.campos_password += 1
        elif tag == "img":
            src = str(datos.get("src", ""))
            ancho = str(datos.get("width", "")).replace("px", "").strip()
            alto = str(datos.get("height", "")).replace("px", "").strip()
            estilo = str(datos.get("style", "")).lower().replace(" ", "")
            if src and ((ancho in ("0", "1") and alto in ("0", "1"))
                        or "display:none" in estilo
                        or "visibility:hidden" in estilo):
                self.pixeles_rastreo += 1
            self._dominio(src)
        elif tag == "script" and datos.get("src"):
            self.scripts_externos += 1
            self._dominio(str(datos["src"]))
        elif tag == "iframe" and datos.get("src"):
            self.iframes += 1
            self._dominio(str(datos["src"]))
        elif tag == "a" and datos.get("href"):
            self._dominio(str(datos["href"]))
        elif tag == "meta" and str(datos.get("http-equiv", "")).lower() == "refresh":
            self.meta_refresh += 1

    def _dominio(self, url: str):
        if url.startswith("//"):
            url = "https:" + url
        try:
            host = urlparse(url).hostname
        except Exception:
            host = None
        if host:
            self.dominios.add(host.lower())


def analizar_payload(ruta_texto: str) -> dict:
    """Devuelve conteos; nunca ejecuta ni contacta la red."""
    contenido = str(ruta_texto or "").strip()
    if contenido.lower().startswith(("http://", "https://", "www.")):
        return {"nivel": "no_validado", "conteos": {}, "error": "url_no_local"}
    ruta = Path(contenido.strip('"').strip("'")).expanduser()
    if not ruta.is_file():
        return {"nivel": "no_validado", "conteos": {},
                "error": "archivo_no_encontrado"}
    try:
        with ruta.open("rb") as archivo:
            crudo = archivo.read(MAX_BYTES + 1)
    except OSError:
        return {"nivel": "error", "conteos": {}, "error": "lectura_fallida"}
    truncado = len(crudo) > MAX_BYTES
    texto = crudo[:MAX_BYTES].decode("utf-8", errors="ignore")
    inspector = _Inspector()
    try:
        inspector.feed(texto)
    except Exception:
        pass
    js = [nombre for nombre, patron in PATRONES_JS.items()
          if re.search(patron, texto, re.IGNORECASE)]
    conteos = {
        "formularios": inspector.formularios,
        "formularios_externos": inspector.formularios_externos,
        "campos_password": inspector.campos_password,
        "pixeles_rastreo": inspector.pixeles_rastreo,
        "scripts_externos": inspector.scripts_externos,
        "iframes": inspector.iframes,
        "meta_refresh": inspector.meta_refresh,
        "dominios_referenciados": len(inspector.dominios),
        "patrones_js": len(js),
    }
    if inspector.campos_password and inspector.formularios_externos:
        nivel = "alto"
    elif (inspector.campos_password or inspector.pixeles_rastreo
          or inspector.meta_refresh or js):
        nivel = "medio"
    elif any(conteos.values()):
        nivel = "bajo"
    else:
        nivel = "sin_indicadores_claros"
    return {"nivel": nivel, "conteos": conteos, "patrones_js": js,
            "truncado": truncado}


def guardar_payload_redactado(analisis: dict, root=None) -> bool:
    if analisis.get("error"):
        return False
    try:
        base = Path(root) if root is not None else Path(__file__).resolve().parents[3]
        carpeta = base / "logs"
        carpeta.mkdir(parents=True, exist_ok=True)
        destino = carpeta / "payload_redactado.jsonl"
        registro = {
            "schema": "scs.xnx.payload/1",
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "nivel": analisis["nivel"],
            "conteos": analisis["conteos"],
            "patrones_js": analisis["patrones_js"],
            "truncado": analisis["truncado"],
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


def responder_payload(ruta_texto: str, ia: str = "xnx", root=None) -> dict:
    contenido = str(ruta_texto or "").strip()
    if not contenido:
        return {"respuesta": "Escribe la ruta local después de /payload. Inspecciono HTML/EML sin ejecutarlo ni abrir enlaces.",
                "delega": "xnx"}
    analisis = analizar_payload(contenido)
    if analisis.get("error") == "url_no_local":
        respuesta = "NO VALIDADO: /payload solo inspecciona archivos locales; no abro ni descargo URLs."
    elif analisis.get("error") == "archivo_no_encontrado":
        respuesta = "NO VALIDADO: no encontré ese archivo local."
    elif analisis.get("error"):
        respuesta = "NO VALIDADO: no pude leer el archivo local."
    else:
        guardado = guardar_payload_redactado(analisis, root=root)
        detalle = ", ".join(
            f"{nombre} ({conteo})"
            for nombre, conteo in analisis["conteos"].items() if conteo)
        if analisis["patrones_js"]:
            detalle += "; JS: " + ", ".join(analisis["patrones_js"])
        if analisis["nivel"] == "sin_indicadores_claros":
            respuesta = ("XentinelX no ve indicadores claros en el archivo local, lobo; "
                         "eso no garantiza que sea seguro.")
        else:
            respuesta = (f"XentinelX inspeccionó sin ejecutar: riesgo {analisis['nivel']} "
                         f"({detalle}). No muestro ruta, título ni dominios.")
        if analisis["truncado"]:
            respuesta += " Solo leí el primer 1 MiB."
        respuesta += (" Quedaron solo conteos en local." if guardado
                      else " NO VALIDADO: no pude guardar la evidencia local.")
    if ia == "pnx":
        respuesta = "Respira. Te paso con XentinelX, que inspecciona la intención. " + respuesta
    elif ia == "cpx":
        respuesta = "Te paso con XentinelX para inspeccionar el payload. " + respuesta
    return {"respuesta": respuesta, "delega": "xnx", "analisis": analisis}
