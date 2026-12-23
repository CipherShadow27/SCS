#!/usr/bin/env python3
# ============================================================
# Archivo:     scs_xnx_metadatos.py  [METADATOS-TRANSMIT-DECK-V1]
# Descripción: XentinelX revisa metadatos sensibles de un archivo.
# Ruta:        TrinityOX/xnx/transmit_deck/scs_xnx_metadatos.py
# Superficie:  chat · acción xnx.metadatos
# Entrada:     ruta local escrita por el operador.
# Root/red:    no. Solo lectura; no limpia ni modifica el archivo.
# Privacidad:  no muestra valores ni ruta; evidencia por categorías
#              en logs/ con permisos 0600.
# Dependencia: exiftool por ruta real; ausencia = NO INSTALADO.
# ============================================================
"""Revisión local de metadatos para el comando /metadatos de XentinelX."""
from __future__ import annotations

import json
import os
import secrets
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

CATEGORIAS = {
    "gps": (
        "GPSLatitude", "GPSLongitude", "GPSPosition", "GPSAltitude",
        "GPSDateTime", "GPSImgDirection",
    ),
    "dispositivo": (
        "Make", "Model", "LensModel", "CameraModelName", "DeviceModelName",
    ),
    "identificadores": (
        "SerialNumber", "CameraSerialNumber", "LensSerialNumber",
        "ImageUniqueID", "DocumentID", "InstanceID", "OriginalDocumentID",
    ),
    "autoria": (
        "Author", "Creator", "Artist", "By-line", "Copyright", "OwnerName",
        "Producer", "Publisher",
    ),
    "fechas": (
        "CreateDate", "DateTimeOriginal", "ModifyDate", "MetadataDate",
        "CreationDate", "ModDate",
    ),
    "software_y_equipo": (
        "Software", "CreatorTool", "HostComputer", "ProcessingSoftware",
        "HistorySoftwareAgent",
    ),
    "miniatura": ("ThumbnailImage", "PreviewImage", "JpgFromRaw"),
}


def _ruta_exiftool() -> str | None:
    for candidata in (
        shutil.which("exiftool"),
        "/usr/bin/exiftool",
        "/usr/local/bin/exiftool",
    ):
        if candidata and Path(candidata).is_file() and os.access(candidata, os.X_OK):
            return candidata
    return None


def analizar_metadatos(ruta_texto: str) -> dict:
    """Devuelve categorías presentes, nunca valores de metadatos."""
    ruta = Path(str(ruta_texto or "").strip().strip('"').strip("'")).expanduser()
    if not ruta.is_file():
        return {"nivel": "no_validado", "categorias": {},
                "error": "archivo_no_encontrado"}
    exiftool = _ruta_exiftool()
    if not exiftool:
        return {"nivel": "no_instalado", "categorias": {},
                "error": "falta_exiftool"}
    try:
        proceso = subprocess.run(
            [exiftool, "-json", "-n", "--", str(ruta)],
            capture_output=True, text=True, timeout=10, check=False,
        )
    except subprocess.TimeoutExpired:
        return {"nivel": "no_validado", "categorias": {}, "error": "timeout"}
    except OSError:
        return {"nivel": "error", "categorias": {}, "error": "ejecucion_fallida"}
    if proceso.returncode != 0:
        return {"nivel": "error", "categorias": {}, "error": "exiftool_fallo"}
    try:
        datos = json.loads(proceso.stdout)
        meta = datos[0] if isinstance(datos, list) and datos else {}
        if not isinstance(meta, dict):
            raise ValueError
    except Exception:
        return {"nivel": "no_validado", "categorias": {},
                "error": "salida_no_validada"}

    categorias = {}
    for categoria, claves in CATEGORIAS.items():
        presentes = [clave for clave in claves if clave in meta]
        if presentes:
            categorias[categoria] = len(presentes)
    if "gps" in categorias or "identificadores" in categorias:
        nivel = "alto"
    elif categorias:
        nivel = "medio"
    else:
        nivel = "sin_categorias_sensibles"
    return {"nivel": nivel, "categorias": categorias}


def guardar_metadatos_redactado(analisis: dict, root=None) -> bool:
    """Guarda solo nivel y conteos por categoría; nunca ruta ni valores."""
    if analisis.get("error"):
        return False
    try:
        base = Path(root) if root is not None else Path(__file__).resolve().parents[3]
        carpeta = base / "logs"
        carpeta.mkdir(parents=True, exist_ok=True)
        destino = carpeta / "metadatos_redactado.jsonl"
        registro = {
            "schema": "scs.xnx.metadatos/1",
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "nivel": analisis["nivel"],
            "categorias": analisis["categorias"],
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


def _base_logs(root=None) -> Path:
    base = Path(root) if root is not None else Path(__file__).resolve().parents[3]
    carpeta = base / "logs"
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta


def _pendiente_path(root=None) -> Path:
    return _base_logs(root) / "metadatos_pendiente.json"


def _preparar_limpieza(ruta_texto: str, root=None) -> dict:
    # LIMPIAR-METADATOS-V1: primer paso, no toca el archivo.
    ruta = Path(str(ruta_texto or "").strip().strip('"').strip("'")).expanduser()
    if not ruta.is_file():
        return {"respuesta": "NO VALIDADO: no encontré ese archivo local; no se tocó nada.",
                "delega": "xnx"}
    if not _ruta_exiftool():
        return {"respuesta": "NO INSTALADO: falta exiftool; no instalé nada ni toqué el archivo.",
                "delega": "xnx"}
    codigo = secrets.token_hex(3).upper()
    pendiente = _pendiente_path(root)
    datos = {"codigo": codigo, "ruta": str(ruta), "expira": time.time() + 300}
    fd = os.open(pendiente, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, json.dumps(datos).encode("utf-8"))
    finally:
        os.close(fd)
    os.chmod(pendiente, 0o600)
    return {
        "respuesta": (
            "Confirmación pendiente: crearé una copia nueva junto al original "
            "con sufijo _sin_metadatos y le quitaré los metadatos. El original "
            f"no se toca. Para confirmar escribe /metadatos confirmar {codigo} "
            "en menos de 5 minutos."
        ),
        "delega": "xnx",
    }


def _confirmar_limpieza(codigo: str, root=None) -> dict:
    # LIMPIAR-METADATOS-V1: segundo paso, copia nueva y verificación.
    pendiente = _pendiente_path(root)
    try:
        datos = json.loads(pendiente.read_text(encoding="utf-8"))
    except Exception:
        return {"respuesta": "NO VALIDADO: no hay limpieza pendiente; empieza con /metadatos limpiar <ruta>.",
                "delega": "xnx"}
    if time.time() > float(datos.get("expira", 0)):
        pendiente.unlink(missing_ok=True)
        return {"respuesta": "NO VALIDADO: la confirmación venció; empieza otra vez con /metadatos limpiar <ruta>.",
                "delega": "xnx"}
    if str(codigo or "").strip().upper() != str(datos.get("codigo", "")):
        return {"respuesta": "NO VALIDADO: código incorrecto; no se tocó nada.",
                "delega": "xnx"}
    pendiente.unlink(missing_ok=True)
    original = Path(str(datos.get("ruta", "")))
    exiftool = _ruta_exiftool()
    if not original.is_file() or not exiftool:
        return {"respuesta": "NO VALIDADO: el archivo o exiftool ya no están disponibles; no se tocó nada.",
                "delega": "xnx"}
    destino = original.with_name(original.stem + "_sin_metadatos" + original.suffix)
    contador = 1
    while destino.exists():
        destino = original.with_name(
            f"{original.stem}_sin_metadatos_{contador}{original.suffix}")
        contador += 1
    try:
        shutil.copy2(original, destino)
        proceso = subprocess.run(
            [exiftool, "-all=", "-overwrite_original", "--", str(destino)],
            capture_output=True, text=True, timeout=20, check=False,
        )
        if proceso.returncode != 0:
            destino.unlink(missing_ok=True)
            return {"respuesta": "NO VALIDADO: exiftool no pudo limpiar la copia; la retiré y el original quedó intacto.",
                    "delega": "xnx"}
    except Exception:
        destino.unlink(missing_ok=True)
        return {"respuesta": "NO VALIDADO: no pude crear la copia limpia; el original quedó intacto.",
                "delega": "xnx"}
    verificacion = analizar_metadatos(str(destino))
    guardar_metadatos_redactado(verificacion, root=root)
    if verificacion.get("error"):
        return {"respuesta": "Copia creada junto al original con sufijo _sin_metadatos, pero NO VALIDADO: no pude verificarla después.",
                "delega": "xnx", "analisis": verificacion}
    if verificacion["categorias"]:
        detalle = ", ".join(
            f"{categoria} ({conteo})"
            for categoria, conteo in verificacion["categorias"].items())
        return {"respuesta": f"Copia creada junto al original con sufijo _sin_metadatos. Verificación: aún quedan categorías ({detalle}); revisa antes de compartir.",
                "delega": "xnx", "analisis": verificacion}
    return {"respuesta": "Copia limpia creada junto al original con sufijo _sin_metadatos. Verificación: sin categorías sensibles conocidas. El original quedó intacto.",
            "delega": "xnx", "analisis": verificacion}


def responder_metadatos(ruta_texto: str, ia: str = "xnx", root=None) -> dict:
    """Respuesta de /metadatos para el puente de comandos de SCS."""
    contenido = str(ruta_texto or "").strip()
    if not contenido:
        return {
            "respuesta": (
                "Escribe la ruta después de /metadatos para revisar, o "
                "/metadatos limpiar <ruta> para preparar una copia limpia "
                "con confirmación. No muestro valores."
            ),
            "delega": "xnx",
        }
    partes = contenido.split(None, 1)
    if partes[0].lower() == "limpiar":
        return _preparar_limpieza(partes[1] if len(partes) > 1 else "", root=root)
    if partes[0].lower() == "confirmar":
        return _confirmar_limpieza(partes[1] if len(partes) > 1 else "", root=root)
    analisis = analizar_metadatos(contenido)
    if analisis.get("error") == "archivo_no_encontrado":
        respuesta = "NO VALIDADO: no encontré ese archivo local. Revisa la ruta y vuelve a intentarlo."
    elif analisis.get("error") == "falta_exiftool":
        respuesta = (
            "NO INSTALADO: falta exiftool para revisar metadatos. "
            "No instalé nada; decidimos juntos si entra a tu Debian."
        )
    elif analisis.get("error"):
        respuesta = "NO VALIDADO: exiftool no devolvió una lectura confiable; el archivo no se tocó."
    else:
        guardado = guardar_metadatos_redactado(analisis, root=root)
        if analisis["nivel"] == "sin_categorias_sensibles":
            respuesta = (
                "XentinelX no ve categorías sensibles conocidas en local, lobo; "
                "eso no garantiza que el archivo sea anónimo."
            )
        else:
            detalle = ", ".join(
                f"{categoria} ({conteo})"
                for categoria, conteo in analisis["categorias"].items()
            )
            respuesta = (
                f"XentinelX ve exposición de metadatos: riesgo {analisis['nivel']} "
                f"({detalle}). No muestro valores ni ruta. Antes de compartirlo, "
                "conviene crear una copia limpia y verificarla."
            )
        if guardado:
            respuesta += " Quedaron solo conteos por categoría en local."
        else:
            respuesta += " NO VALIDADO: no pude guardar la evidencia local por categorías."
    if ia == "pnx":
        respuesta = "Respira. Te paso con XentinelX, que revisa la exposición. " + respuesta
    elif ia == "cpx":
        respuesta = "Te paso con XentinelX para revisar metadatos. " + respuesta
    return {"respuesta": respuesta, "delega": "xnx", "analisis": analisis}
