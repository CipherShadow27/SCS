#!/usr/bin/env python3
# ============================================================
# Archivo:     scs_xnx_enlace.py  [ENLACE-ACTIVO-V1]
# Descripción: XentinelX audita un enlace con red activa confirmada.
# Ruta:        TrinityOX/xnx/transmit_deck/scs_xnx_enlace.py
# Superficie:  chat · acción xnx.enlace
# Entrada:     URL http/https + confirmación en segundo paso.
# Root/red:    red solo tras confirmar; sin ipinfo ni terceros extra.
# Seguridad:   bloquea localhost/privadas/reservadas en cada salto,
#              fija la IP validada y valida TLS con SNI del host.
# Privacidad:  burbuja redactada; evidencia sin URL, ruta ni IP.
# ============================================================
"""Auditoría activa y acotada para el comando /enlace de XentinelX."""
from __future__ import annotations

import http.client
import ipaddress
import json
import os
import secrets
import socket
import ssl
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qsl, urljoin, urlparse

MAX_SALTOS = 5
TIMEOUT = 8
ACORTADORES = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd",
    "cutt.ly", "rebrand.ly", "shorturl.at", "ngrok.io", "ngrok-free.app",
    "trycloudflare.com", "serveo.net", "loca.lt",
}
HOSTING = (
    ".pages.dev", ".vercel.app", ".github.io", ".netlify.app", ".web.app",
    ".firebaseapp.com", ".onrender.com", ".herokuapp.com", ".surge.sh",
    ".glitch.me", ".replit.app",
)
RASTREO = {"fbclid", "gclid", "msclkid", "mc_cid", "mc_eid", "igshid"}


def _validar_url(url: str):
    partes = urlparse(str(url or "").strip())
    if partes.scheme not in ("http", "https") or not partes.hostname:
        return None, "url_invalida"
    if partes.username or partes.password:
        return None, "credenciales_en_url"
    host = partes.hostname.lower().rstrip(".")
    if host in ("localhost",) or host.endswith((".local", ".internal", ".lan")):
        return None, "destino_local"
    try:
        puerto = partes.port or (443 if partes.scheme == "https" else 80)
    except ValueError:
        return None, "puerto_invalido"
    if puerto not in (80, 443, 8080, 8443):
        return None, "puerto_no_permitido"
    return partes, None


def _ips_publicas(host: str, puerto: int):
    try:
        literal = ipaddress.ip_address(host)
        direcciones = [literal]
    except ValueError:
        try:
            infos = socket.getaddrinfo(host, puerto, type=socket.SOCK_STREAM)
        except OSError:
            return None, "dns_no_validado"
        direcciones = []
        for info in infos:
            try:
                ip = ipaddress.ip_address(info[4][0])
            except Exception:
                continue
            if ip not in direcciones:
                direcciones.append(ip)
    if not direcciones:
        return None, "dns_no_validado"
    if any(not ip.is_global for ip in direcciones):
        return None, "destino_no_publico"
    return direcciones, None


def _peticion(partes, ip):
    host = partes.hostname.lower().rstrip(".")
    puerto = partes.port or (443 if partes.scheme == "https" else 80)
    ruta = partes.path or "/"
    if partes.query:
        ruta += "?" + partes.query
    conexion = http.client.HTTPConnection(str(ip), puerto, timeout=TIMEOUT)
    if partes.scheme == "https":
        contexto = ssl.create_default_context()
        conexion.sock = contexto.wrap_socket(
            socket.create_connection((str(ip), puerto), timeout=TIMEOUT),
            server_hostname=host,
        )
    host_header = f"[{host}]" if ":" in host else host
    if partes.port:
        host_header += f":{puerto}"
    conexion.request(
        "GET", ruta,
        headers={
            "Host": host_header,
            "User-Agent": "SCS-XentinelX/1.0",
            "Range": "bytes=0-1023",
            "Connection": "close",
        },
    )
    respuesta = conexion.getresponse()
    estado = respuesta.status
    ubicacion = respuesta.getheader("Location")
    respuesta.read(4096)
    conexion.close()
    return estado, ubicacion


def auditar_enlace(url: str) -> dict:
    actual = str(url or "").strip()
    saltos = 0
    categorias = set()
    estado = None
    host_final = None
    while True:
        partes, error = _validar_url(actual)
        if error:
            return {"nivel": "no_validado", "error": error,
                    "categorias": sorted(categorias), "saltos": saltos}
        host = partes.hostname.lower().rstrip(".")
        host_final = host
        if partes.scheme == "http":
            categorias.add("http_sin_tls")
        if host in ACORTADORES or any(host.endswith("." + d) for d in ACORTADORES):
            categorias.add("acortador_o_tunel")
        if host.endswith(HOSTING):
            categorias.add("hosting_compartido")
        if "xn--" in host:
            categorias.add("punycode")
        parametros = [k.lower() for k, _ in parse_qsl(partes.query)]
        if any(k.startswith("utm_") or k in RASTREO for k in parametros):
            categorias.add("parametros_rastreo")
        puerto = partes.port or (443 if partes.scheme == "https" else 80)
        ips, error = _ips_publicas(host, puerto)
        if error:
            return {"nivel": "no_validado", "error": error,
                    "categorias": sorted(categorias), "saltos": saltos,
                    "host_final": host_final}
        try:
            estado, ubicacion = _peticion(partes, ips[0])
        except (OSError, http.client.HTTPException, ssl.SSLError):
            return {"nivel": "no_validado", "error": "conexion_no_validada",
                    "categorias": sorted(categorias), "saltos": saltos,
                    "host_final": host_final}
        if estado in (301, 302, 303, 307, 308) and ubicacion:
            if saltos >= MAX_SALTOS:
                return {"nivel": "no_validado", "error": "demasiadas_redirecciones",
                        "categorias": sorted(categorias), "saltos": saltos,
                        "host_final": host_final, "estado_http": estado}
            actual = urljoin(actual, ubicacion)
            saltos += 1
            continue
        break
    if "acortador_o_tunel" in categorias and "http_sin_tls" in categorias:
        nivel = "alto"
    elif categorias:
        nivel = "medio"
    else:
        nivel = "sin_indicadores_claros"
    return {"nivel": nivel, "categorias": sorted(categorias),
            "saltos": saltos, "host_final": host_final, "estado_http": estado}


def _base_logs(root=None) -> Path:
    base = Path(root) if root is not None else Path(__file__).resolve().parents[3]
    carpeta = base / "logs"
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta


def _guardar(analisis: dict, root=None) -> bool:
    try:
        destino = _base_logs(root) / "enlace_redactado.jsonl"
        registro = {
            "schema": "scs.xnx.enlace/1",
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "nivel": analisis["nivel"],
            "categorias": analisis.get("categorias", []),
            "saltos": analisis.get("saltos", 0),
            "estado_http": analisis.get("estado_http"),
            "error": analisis.get("error"),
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


def _preparar(url: str, root=None) -> dict:
    partes, error = _validar_url(url)
    if error:
        return {"respuesta": "NO VALIDADO: enlace no permitido para auditoría activa; no hice red.",
                "delega": "xnx"}
    codigo = secrets.token_hex(3).upper()
    pendiente = _base_logs(root) / "enlace_pendiente.json"
    datos = {"codigo": codigo, "url": str(url).strip(), "expira": time.time() + 300}
    fd = os.open(pendiente, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, json.dumps(datos).encode("utf-8"))
    finally:
        os.close(fd)
    os.chmod(pendiente, 0o600)
    return {"respuesta": (
        "Confirmación pendiente: haré una petición de red acotada y seguiré "
        "hasta 5 redirecciones públicas. El destino verá tu IP actual y no "
        "usaré ipinfo. Para confirmar escribe "
        f"/enlace confirmar {codigo} en menos de 5 minutos."),
        "delega": "xnx"}


def _confirmar(codigo: str, root=None) -> dict:
    pendiente = _base_logs(root) / "enlace_pendiente.json"
    try:
        datos = json.loads(pendiente.read_text(encoding="utf-8"))
    except Exception:
        return {"respuesta": "NO VALIDADO: no hay enlace pendiente; empieza con /enlace <url>.",
                "delega": "xnx"}
    if time.time() > float(datos.get("expira", 0)):
        pendiente.unlink(missing_ok=True)
        return {"respuesta": "NO VALIDADO: la confirmación venció; empieza otra vez con /enlace <url>.",
                "delega": "xnx"}
    if str(codigo or "").strip().upper() != str(datos.get("codigo", "")):
        return {"respuesta": "NO VALIDADO: código incorrecto; no hice red.",
                "delega": "xnx"}
    pendiente.unlink(missing_ok=True)
    analisis = auditar_enlace(str(datos.get("url", "")))
    guardado = _guardar(analisis, root=root)
    if analisis.get("error"):
        respuesta = (f"NO VALIDADO: auditoría detenida ({analisis['error']}); "
                     f"saltos {analisis.get('saltos', 0)}.")
    else:
        detalle = ", ".join(analisis["categorias"]) or "sin indicadores claros"
        respuesta = (f"XentinelX auditó el enlace: riesgo {analisis['nivel']} "
                     f"({detalle}); HTTP {analisis['estado_http']}, "
                     f"{analisis['saltos']} redirección(es), destino final "
                     f"{analisis['host_final']}. No muestro ruta, parámetros ni IP.")
    respuesta += (" Quedaron solo categorías en local." if guardado
                  else " NO VALIDADO: no pude guardar la evidencia local.")
    return {"respuesta": respuesta, "delega": "xnx", "analisis": analisis}


def responder_enlace(texto: str, ia: str = "xnx", root=None) -> dict:
    contenido = str(texto or "").strip()
    if not contenido:
        return {"respuesta": "Escribe la URL después de /enlace. Primero te pediré confirmación antes de hacer red.",
                "delega": "xnx"}
    partes = contenido.split(None, 1)
    if partes[0].lower() == "confirmar":
        resultado = _confirmar(partes[1] if len(partes) > 1 else "", root=root)
    else:
        resultado = _preparar(contenido, root=root)
    if ia == "pnx":
        resultado["respuesta"] = "Respira. Te paso con XentinelX, que audita enlaces. " + resultado["respuesta"]
    elif ia == "cpx":
        resultado["respuesta"] = "Te paso con XentinelX para auditar el enlace. " + resultado["respuesta"]
    return resultado
