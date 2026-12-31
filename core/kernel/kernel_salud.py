# core/kernel_salud.py — Telemetría interna y registro de eventos.
# Todo local: nada sale del equipo. Módulo ilegible o ausente se declara.
#
# Fuentes reales de registro en SCS:
# - logs/asistente_YYYY-MM-DD.log: sensor .onion (core/sensor_onion_tarjeta.py)
# - logs/scs_audit.log: scripts TrinityOX (TrinityOX/quarantine/lib/common.sh)
# - logs/auth.log y logs/scs_system.log: rutas declaradas en
#   core/resource_manager.py; en el repo actual no hay un escritor activo
#   para ellas, por lo que pueden contener solo historial antiguo.
# Por eso la selección es por fecha de modificación y por la marca de
# tiempo de cada línea, nunca por orden alfabético del nombre.
import ast
import re
import sqlite3  # LOGS-ROLES-V1
from datetime import datetime, timedelta, timezone
from pathlib import Path

NIVELES = ("debug", "info", "warn", "error")
_PESO = {nivel: i for i, nivel in enumerate(NIVELES)}
_MODULOS = [
    ("Login", "TrinityOX/cerberox/core/ui/enters/cp_login_frame.py"),
    ("Cerberus", "TrinityOX/cerberox/core/ui/enters/cv_loading_frame.py"),
    ("Génesis", "ui/tnxc_dashboard_frame.py"),
    ("PrimeNodeX", "TrinityOX/pnx/ui/pantalla.py"),
    ("XentinelX", "TrinityOX/xnx/ui/pantalla.py"),
    ("CypherX", "TrinityOX/cpx/ui/pantalla.py"),
    ("Sensor .onion", "core/red/sensor_onion_tarjeta.py"),
    ("Chat Trinity", "brain/chat_brain.py"),
    ("KERNEL", "TrinityOX/shared/kernel/ui/pantalla.py"),
]
# Un registro se considera vigente si su archivo cambió en esta ventana.
VENTANA_VIGENTE = timedelta(hours=48)
_MESES = {
    "ene": 1, "jan": 1, "feb": 2, "mar": 3, "abr": 4, "apr": 4,
    "may": 5, "jun": 6, "jul": 7, "ago": 8, "aug": 8, "sep": 9,
    "sept": 9, "oct": 10, "nov": 11, "dic": 12, "dec": 12,
}
_RE_ISO = re.compile(
    r"(20\d{2})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2}):(\d{2})")
_RE_FECHA_NOMBRE = re.compile(r"(20\d{2})-(\d{2})-(\d{2})")
_RE_HORA = re.compile(r"^\s*\[?(\d{2}):(\d{2}):(\d{2})\b")
_RE_FECHA_TEXTO = re.compile(
    r"\b(\d{1,2})\s+([A-Za-zÁÉÍÓÚáéíóú]{3,4})\.?\s+(20\d{2})\s+"
    r"(\d{2}):(\d{2}):(\d{2})\b")
_RE_CTIME = re.compile(
    r"\b([A-Za-z]{3})\s+(\d{1,2})\s+(\d{2}):(\d{2}):(\d{2})\s+(20\d{2})\b")


def _raiz(raiz=None):
    if raiz:
        return Path(raiz)
    for base in [Path(__file__).resolve().parents[2], Path.cwd()]:
        if (base / "main.py").is_file():
            return base
    return Path.cwd()


def telemetria_modulos(raiz=None):
    """Estado por módulo sin ejecutar su código: presencia + sintaxis."""
    raiz = _raiz(raiz)
    salida = []
    for nombre, rel in _MODULOS:
        ruta = raiz / rel
        if not ruta.is_file():
            salida.append((nombre, "con fallo", f"no se encontró {rel}"))
            continue
        try:
            ast.parse(ruta.read_text(encoding="utf-8", errors="ignore"))
            salida.append((nombre, "en línea", rel))
        except SyntaxError as error:
            salida.append((nombre, "con fallo",
                           f"error de sintaxis línea {error.lineno}"))
        except OSError:
            salida.append((nombre, "NO VALIDADO", f"no se pudo leer {rel}"))
    return salida


def clasificar_linea(linea):
    """Nivel real declarado en la línea; sin marca explícita es info.

    No se infiere error/aviso por palabras sueltas dentro del mensaje:
    solo cuentan marcas de nivel de los formatos que SCS escribe
    ([INFO], INFO |, [onion/medio], Traceback)."""
    texto = linea or ""
    alto = texto.upper()
    if "TRACEBACK" in alto:
        return "error"
    sensor = re.search(r"\[ONION/(BAJO|MEDIO|ALTO)\]", alto)
    if sensor:
        return {"BAJO": "info", "MEDIO": "warn",
                "ALTO": "error"}[sensor.group(1)]
    marca = re.search(
        r"(?:^|[\[\|\s])(DEBUG|INFO|WARN|WARNING|ERROR|ERR|CRITICAL)"
        r"(?:\]|\s*\||\s+-|\s|:)", alto)
    if marca:
        nivel = marca.group(1).lower()
        return {"warning": "warn", "err": "error",
                "critical": "error"}.get(nivel, nivel)
    return "info"


def _fecha_linea(linea, ruta, modificado):
    """Marca de tiempo de la línea; si no trae, la del archivo."""
    m = _RE_ISO.search(linea)
    if m:
        try:
            return datetime(*(int(x) for x in m.groups()))
        except ValueError:
            pass
    m = _RE_FECHA_TEXTO.search(linea)
    if m:
        dia, mes, anio, hora, minuto, segundo = m.groups()
        mes = _MESES.get(mes.lower().rstrip("."))
        if mes:
            try:
                return datetime(int(anio), mes, int(dia), int(hora),
                                int(minuto), int(segundo))
            except ValueError:
                pass
    m = _RE_CTIME.search(linea)
    if m:
        mes, dia, hora, minuto, segundo, anio = m.groups()
        mes = _MESES.get(mes.lower())
        if mes:
            try:
                return datetime(int(anio), mes, int(dia), int(hora),
                                int(minuto), int(segundo))
            except ValueError:
                pass
    m = _RE_HORA.search(linea)
    if m:
        # asistente_YYYY-MM-DD.log escribe solo la hora.
        nombre = _RE_FECHA_NOMBRE.search(ruta.name)
        if nombre:
            try:
                fecha = datetime(*(int(x) for x in nombre.groups()))
                return fecha.replace(hour=int(m.group(1)),
                                     minute=int(m.group(2)),
                                     second=int(m.group(3)))
            except ValueError:
                pass
        return modificado.replace(hour=int(m.group(1)),
                                  minute=int(m.group(2)),
                                  second=int(m.group(3)), microsecond=0)
    return modificado


def _lineas_finales(ruta, max_bytes=262144, max_lineas=400):
    """Últimas líneas sin cargar archivos enormes en memoria."""
    with ruta.open("rb") as archivo:
        archivo.seek(0, 2)
        tamano = archivo.tell()
        archivo.seek(max(0, tamano - max_bytes))
        datos = archivo.read()
    texto = datos.decode("utf-8", errors="ignore")
    lineas = texto.splitlines()
    if tamano > max_bytes and lineas:
        lineas = lineas[1:]  # primera línea puede venir cortada
    return lineas[-max_lineas:]


def estado_logger(raiz=None, nivel_minimo="info",
                  silencio_produccion=False, max_lineas=120, ahora=None,
                  categoria="todas", usuario=None, alcance="total"):
    # LOGS-ROLES-V1: FIXER alcance total; RUNNER/GHOST propio;
    # sin alcance (VIGÍA) no se lee ningún registro.
    """Eventos recientes reales, mezclados en orden cronológico.

    Selecciona los archivos por modificación más reciente (no por
    nombre), mezcla sus líneas por marca de tiempo y declara si no hay
    registro vigente. Nunca inventa eventos. Devuelve un dict con
    texto, conteos, fuente, modificado, vigente y archivos."""
    raiz = _raiz(raiz)
    ahora = ahora or datetime.now()
    minimo = _PESO.get(nivel_minimo, 1)
    if silencio_produccion:
        minimo = max(minimo, _PESO["warn"])
    conteos = {nivel: 0 for nivel in NIVELES}
    if alcance is None:
        return {"texto": "Registro de eventos · Requiere RUNNER.",
                "conteos": conteos, "fuente": None, "modificado": None,
                "vigente": False, "archivos": []}
    carpeta = raiz / "logs"
    base = {"texto": "", "conteos": conteos, "fuente": None,
            "modificado": None, "vigente": False, "archivos": []}
    # Sin carpeta logs/ aún puede haber audit_events en la BD.
    # Categorías v3.4: un archivo por categoría. "historial" = legacy
    # (auth/scs_audit/scs_system/asistente_*), solo lectura, nunca se
    # escribe en ellos. "todas" mezcla vigentes + historial.
    _vigentes = {"accesos.log", "errores.log", "scripts.log",
                 "seguridad.log", "sistema.log", "roles.log"}
    candidatos = []
    for ruta in carpeta.glob("*.log"):
        if categoria in ("accesos", "errores", "scripts", "seguridad",
                         "sistema", "roles") and ruta.name != categoria + ".log":
            continue
        if categoria == "historial" and ruta.name in _vigentes:
            continue
        try:
            if ruta.is_file():
                candidatos.append((ruta.stat().st_mtime, ruta))
        except OSError:
            continue
    # LOGS-ROLES-V1: las categorías vigentes SIEMPRE entran primero.
    # Antes el corte de 12 por mtime dejaba fuera accesos/roles/etc.
    # cuando había muchos diarios legacy tocados recientemente.
    candidatos.sort(key=lambda par: par[0], reverse=True)
    vigentes = [p for p in candidatos if p[1].name in _vigentes]
    legacy = [p for p in candidatos if p[1].name not in _vigentes]
    seleccionados = (vigentes + legacy)[:12] if categoria == "todas" \
        else candidatos[:12]
    if not seleccionados and categoria not in ("historial",):
        seleccionados = []  # puede haber solo audit_events en BD
    eventos = []
    errores = []
    for orden_archivo, (mtime, ruta) in enumerate(seleccionados):
        modificado = datetime.fromtimestamp(mtime)
        try:
            lineas = _lineas_finales(ruta)
        except OSError:
            errores.append(ruta.name)
            continue
        for indice, linea in enumerate(lineas):
            if not linea.strip():
                continue
            fecha = _fecha_linea(linea, ruta, modificado)
            eventos.append((fecha, mtime, -orden_archivo, indice,
                            ruta.name, linea.strip()))
    # LOGS-ROLES-V1: audit_events (BD roles) como fuente real,
    # sin duplicar la línea ya escrita en logs/<categoria>.log.
    if categoria in ("todas", "roles", "accesos"):
        bd = raiz / "db" / "scs.db"
        if bd.is_file():
            try:
                con = sqlite3.connect(f"file:{bd}?mode=ro", uri=True)
                try:
                    filas = con.execute(
                        "SELECT ts, username, category, event, result,"
                        " detail FROM audit_events ORDER BY id DESC"
                        " LIMIT 200").fetchall()
                finally:
                    con.close()
                for ts, user, cat, ev, res, det in filas:
                    if categoria != "todas" and cat != categoria:
                        continue
                    try:
                        fecha = datetime.fromisoformat(
                            str(ts).replace("Z", "+00:00"))
                        if fecha.tzinfo is not None:
                            fecha = fecha.astimezone().replace(tzinfo=None)
                    except ValueError:
                        continue
                    def _es_dup(f, l):
                        if not (cat in l and f"usuario={user}" in l
                                and ev in l):
                            return False
                        m = re.search(r"([+-])(\d{2}):(\d{2})", l)
                        f_utc = f
                        if m:
                            delta = timedelta(hours=int(m.group(2)),
                                              minutes=int(m.group(3)))
                            f_utc = f - delta if m.group(1) == "+"                                 else f + delta
                        fecha_utc = fecha
                        try:
                            fecha_utc = datetime.fromisoformat(
                                str(ts).replace("Z", "+00:00"))
                            if fecha_utc.tzinfo is not None:
                                fecha_utc = fecha_utc.astimezone(
                                    timezone.utc).replace(tzinfo=None)
                        except ValueError:
                            pass
                        return abs((fecha_utc - f_utc).total_seconds()) <= 180
                    duplicado = any(_es_dup(f, l)
                                    for f, _m, _o, _i, _n, l in eventos)
                    if duplicado:
                        continue
                    linea = (f"{fecha:%Y-%m-%dT%H:%M:%S} | INFO | {cat} | "
                             f"{ev} | usuario={user or '-'} | "
                             f"resultado={res or '-'} | "
                             f"detalle={det or '-'}")
                    eventos.append((fecha, fecha.timestamp(), 1, 0,
                                    "audit_events", linea))
            except Exception:
                errores.append("audit_events")
    if alcance == "propio" and usuario:
        eventos = [e for e in eventos
                   if f"usuario={usuario}" in e[5]
                   or f"usuario={usuario} " in e[5]
                   or f"usuario={usuario} via" in e[5]]
    if not eventos and not seleccionados:
        base["texto"] = ("Sin archivos de registro todavía. "
                         "NO VALIDADO: no hay registro vigente.")
        return base
    eventos.sort(key=lambda e: (e[0], e[1], e[2], e[3]))
    recientes = eventos[-400:]
    visibles = []
    for _fecha, _mtime, _orden, _indice, nombre, linea in recientes:
        nivel = clasificar_linea(linea)
        conteos[nivel] += 1
        if _PESO[nivel] >= minimo:
            visibles.append(f"[{nivel}] {linea}")
    if seleccionados:
        mtime_reciente, ruta_reciente = seleccionados[0]
        modificado_reciente = datetime.fromtimestamp(mtime_reciente)
    else:
        modificado_reciente = eventos[-1][0] if eventos else ahora
        ruta_reciente = Path("audit_events")
    vigente = (ahora - modificado_reciente) <= VENTANA_VIGENTE
    base.update({
        "fuente": ruta_reciente.name,
        "modificado": modificado_reciente,
        "vigente": vigente,
        "archivos": [ruta.name for _m, ruta in seleccionados],
    })
    encabezado = (
        f"Fuente más reciente: {ruta_reciente.name} · modificado "
        f"{modificado_reciente:%Y-%m-%d %H:%M:%S} · "
        + ("registro vigente." if vigente else
           "SIN REGISTRO VIGENTE en las últimas 48 h; "
           "se muestra el historial más reciente disponible."))
    if errores:
        encabezado += (" NO VALIDADO al leer: " + ", ".join(errores) + ".")
    if visibles:
        cuerpo = "\n".join(visibles[-max_lineas:])
    elif any(conteos.values()):
        cuerpo = ("Hay eventos reales, pero el filtro de nivel"
                  + (" y el silencio en producción" if silencio_produccion
                     else "")
                  + f" los oculta. Conteos: {conteos}. "
                    "Baja el nivel mínimo o desactiva el silencio.")
    else:
        cuerpo = f"Sin eventos en el nivel elegido. Conteos: {conteos}."
    base["texto"] = encabezado + "\n" + cuerpo
    return base


def leer_logger(raiz=None, nivel_minimo="info", silencio_produccion=False,
                max_lineas=120):
    """Compatibilidad: devuelve (texto, conteos_por_nivel)."""
    estado = estado_logger(raiz, nivel_minimo, silencio_produccion,
                           max_lineas)
    return estado["texto"], estado["conteos"]


def marca_tiempo():
    return datetime.now().strftime("%H:%M:%S")
