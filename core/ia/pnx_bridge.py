# PNX-UNIFICADO-V1 + PNX-PLAN-VISIBLE-V1
"""Sensores -> Bus de Evidencia -> Arquitecto (PrimeNodeX).

XentinelX/CypherX recolectan; PrimeNodeX traduce a plan humano.
Evidencia estructurada y redactada con vigencia: nunca salida cruda
a Groq/nube, nunca IP publica completa, rutas personales ni secretos.
Un trabajo a la vez (Core2Quad): candado, secuencial.
El registro unico vive en core/registro_chequeos.py; el plan puro en
TrinityOX/pnx/pack_watch/scs_pnx_plan_builder.py (consolidar, sin re-ejecutar).
"""
import ipaddress
import importlib.util
import json
import os
import re
import subprocess
import sys
import threading
import time
from datetime import date, datetime
from pathlib import Path

try:
    from core.registro.registro_chequeos import CATALOGO, POR_CLAVE as _REG
    from core.registro.registro_chequeos import catalogo, comando_para, root_of
except Exception:  # import directo sin paquete core en path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from core.registro.registro_chequeos import CATALOGO, POR_CLAVE as _REG
    from core.registro.registro_chequeos import catalogo, comando_para, root_of

_LOCK = threading.Lock()
_ULTIMOS = []
MAX_EVENTOS = 20
POR_CLAVE = {c[0]: c[:8] for c in _REG.values()}
NOMBRES = {"pnx": "PrimeNodeX", "xnx": "XentinelX", "cpx": "CypherX"}


def _modulo_engano_xnx():
    # ENGANO-TRANSMIT-DECK-V1
    """Carga /engaño desde su superficie transmit_deck, sin red."""
    ruta = (_base_scs() / "TrinityOX" / "xnx" / "transmit_deck"
            / "scs_xnx_engano.py")
    spec = importlib.util.spec_from_file_location("scs_xnx_engano", ruta)
    if spec is None or spec.loader is None:
        raise ImportError("No se pudo cargar scs_xnx_engano.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def _modulo_comando_xnx():
    # COMANDO-TRANSMIT-DECK-V1
    """Carga /comando desde transmit_deck; nunca ejecuta lo auditado."""
    ruta = (_base_scs() / "TrinityOX" / "xnx" / "transmit_deck"
            / "scs_xnx_comando.py")
    spec = importlib.util.spec_from_file_location("scs_xnx_comando", ruta)
    if spec is None or spec.loader is None:
        raise ImportError("No se pudo cargar scs_xnx_comando.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def redact(text):
    text = str(text or "")

    def _v4(m):
        ip = m.group(0)
        try:
            o = ipaddress.ip_address(ip)
            if o.is_private or o.is_loopback or o.is_link_local:
                return ip
        except Exception:
            return ip
        p = ip.split(".")
        return "%s.•••.•••.%s" % (p[0], p[-1])

    text = re.sub(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", _v4, text)

    def _v6(m):
        ip = m.group(0)
        try:
            o = ipaddress.ip_address(ip)
            if o.is_private or o.is_loopback or o.is_link_local:
                return ip
        except Exception:
            return ip
        return ip.split(":")[0] + ":•••:•••"

    text = re.sub(r"\b(?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{1,4}\b",
                  _v6, text)
    text = re.sub(
        r"(?i)(token|password|passwd|secret|api[_-]?key|clave)\s*[:=]\s*\S+",
        r"\1=[redactado]", text)
    text = re.sub(r"(?<![\w])/(?:home|Users|tmp|var|etc|opt|usr|bsl[^\s/]*)/[^\s)]*",
                  "[ruta]", text)
    return "".join(c for c in text if ord(c) <= 0xFFFF and ord(c) != 0xFE0F)


def classify(lines, code):
    """Estados separados: atencion / no_validado / error / ok."""
    joined = "\n".join(lines)
    # BOOT-DOCTOR-PLAN-V1 tabla unica scs_lib: 10 hallazgo,
    # 20-25 no validado (no instalado/permiso/entrada/timeout/
    # cancelado). Antes 10 caia como "error" generico.
    if code in (2, 10):
        return "atencion"
    if code in (20, 21, 22, 23, 24, 25, 124):
        return "no_validado"
    if "NO INSTALADO" in joined or "SIN PERMISO" in joined:
        return "no_validado"
    if code not in (0, 2):
        return "error"
    if "NO VALIDADO" in joined:
        return "no_validado"
    if "[!!]" in joined:
        return "atencion"
    # BOOT-DOCTOR-PLAN-V2 analyze_system cierra FIN: ATENCION
    # pero sale con codigo 0; el FIN declarado tambien cuenta
    # como hallazgo, con o sin acento.
    if "FIN: ATENCIÓN" in joined or "FIN: ATENCION" in joined:
        return "atencion"
    return "ok"


def evento(clave, estado, hallazgos, codigo=0, duracion_ms=0,
           usuario="", rol="", resultado=None):
    c = _REG.get(clave)
    ev = {"clave": clave,
          "ia": c[1] if c else "pnx",
          "script": Path(c[4]).name if c else clave,
          "codename": c[5] if c else clave.upper(),
          "etiqueta": c[2] if c else clave,
          "estado": estado,
          "hallazgos": [redact(h)[:420] for h in (hallazgos or [])[:6]],
          "beneficio": c[7] if c else "",
          "codigo": codigo,
          "usuario": redact(usuario), "rol": rol,
          "duracion_ms": int(duracion_ms),
          "vigencia_min": int(c[10]) if c else 60,
          "timestamp": datetime.now().isoformat(timespec="seconds"),
          "evidencia": "registro scripts/seguridad"}
    # BOOT-DOCTOR-PLAN-V1 evidencia estructurada del contrato,
    # ya redactada; el plan la consume sin leer la terminal.
    if isinstance(resultado, dict):
        ev["resultado_estado"] = resultado.get("status")
        ev["evidencia_estructurada"] = resultado.get("evidence") or []
        ev["precaucion_falso_positivo"] = bool(
            resultado.get("precaucion_falso_positivo"))
        ev["next_step"] = redact(resultado.get("next_step") or "")
    _ULTIMOS.append(ev)
    del _ULTIMOS[:-MAX_EVENTOS]
    return ev


def ultimos(ia=None):
    # PLAN-POR-PANTALLA-V3 eventos de una sola IA duena.
    if ia in NOMBRES:
        return [e for e in _ULTIMOS if e.get("ia") == ia]
    return list(_ULTIMOS)


def _eventos_pantalla(eventos, ia=None):
    """PLAN-POR-PANTALLA-V3 fase actual: cada pantalla ve
    solo las alertas de su IA. La herencia entre IA se
    activa en las fases de comunicacion, no aqui. Ademas
    deduplica por chequeo (queda el evento mas reciente):
    repetir una revision no duplica pasos del plan."""
    salida = {}
    for ev in eventos or []:
        if ia in NOMBRES and ev.get("ia") != ia:
            continue
        clave = (ev.get("ia"), ev.get("clave")
                 or ev.get("etiqueta") or id(ev))
        if clave in salida:
            del salida[clave]
        salida[clave] = ev
    return list(salida.values())


def _consolidar(eventos):
    """Plan puro de plan_builder; fallback minimo si no carga."""
    try:
        ruta = root_of() / "TrinityOX/pnx/pack_watch/scs_pnx_plan_builder.py"
        spec = importlib.util.spec_from_file_location(
            "scs_pnx_plan_builder", ruta)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.consolidar(eventos), mod.lineas_plan
    except Exception:
        return None, None


def plan_pnx(eventos=None, ia=None):
    eventos = _eventos_pantalla(
        eventos if eventos is not None else _ULTIMOS, ia)
    if not eventos:
        if ia in NOMBRES:
            return ["PrimeNodeX contigo. Sin hallazgos de %s "
                    "en esta sesion." % NOMBRES[ia],
                    "Ejecuta una revision en su pantalla y te "
                    "armo el plan paso a paso."]
        return ["PrimeNodeX contigo. Aun no hay analisis en esta sesion.",
                "Pulsa Salud de la manada o pide /salud y te armo el plan."]
    datos, lineas = _consolidar(eventos)
    if datos is not None:
        return lineas(datos)
    return ["=== PrimeNodeX | Plan de la manada ===",
            "PASO 1: Repite Salud de la manada; el plan no se pudo armar.",
            "FIN: OK"]


def plan_datos(eventos=None, ia=None):
    # PNX-PLAN-VISIBLE-V1 consolidado completo para panel guiado.
    # PLAN-POR-PANTALLA-V3 con ia, solo alertas de esa IA y
    # sin pasos duplicados; el plan lleva su pantalla duena.
    eventos = _eventos_pantalla(
        eventos if eventos is not None else _ULTIMOS, ia)
    if ia in NOMBRES and not eventos:
        return {"checklist": [], "resumen": [], "indice": None,
                "indice_motivo": "sin revision propia en sesion",
                "estado": "SIN_HALLAZGOS", "atencion": False,
                "ia_pantalla": ia}
    datos, _ = _consolidar(eventos)
    if datos is None:
        return {"checklist": [{"paso": 1, "titulo": "Sin plan",
                "texto": "Pulsa Salud de la manada.", "evidencia": [],
                "accion_ui": None, "pide_resultado": True,
                "ia": ia, "clave": None}],
                "resumen": [], "indice": None,
                "indice_motivo": "aun no hay evidencia",
                "estado": "NO_VALIDADO", "atencion": False,
                "ia_pantalla": ia}
    datos = dict(datos)
    datos["ia_pantalla"] = ia
    return datos


def checklist_pnx(eventos=None, ia=None):
    eventos = _eventos_pantalla(
        eventos if eventos is not None else _ULTIMOS, ia)
    datos, _ = _consolidar(eventos)
    if datos is None:
        return [{"paso": 1, "texto": "Pulsa Salud de la manada.",
                 "pide_resultado": True}]
    return datos["checklist"]


def briefing(eventos=None, ia=None):
    """3 lineas para Genesis; silencio de tarjeta si todo limpio.
    PLAN-POR-PANTALLA-V3 con ia, solo esa zona: una alerta de
    XNX/CPX no se anuncia como salud de PrimeNodeX."""
    eventos = _eventos_pantalla(
        eventos if eventos is not None else _ULTIMOS, ia)
    att = [e for e in eventos if e.get("estado") in ("atencion", "error")]
    nv = [e for e in eventos if e.get("estado") == "no_validado"]
    if att:
        return ["PrimeNodeX contigo. %s marco atencion en %s." % (
                    NOMBRES.get(att[0]["ia"], att[0]["ia"]),
                    str(att[0]["etiqueta"]).lower()),
                "Ganaste deteccion temprana sin tocar root.",
                "Pide mi plan y lo resolvemos paso a paso."]
    if nv:
        return ["PrimeNodeX contigo. Queda NO VALIDADO: %s." % (
                    str(nv[0]["etiqueta"]).lower()),
                "No es peligro confirmado; falta herramienta, permiso o dato.",
                "Mi checklist te dice como cerrarlo."]
    return ["PrimeNodeX contigo. La manada esta en orden.",
            "XentinelX y CypherX en guardia; yo a tu lado.",
            "Pide /salud o Salud de la manada cuando quieras."]


def prompt_plan_redactado(eventos=None, ia=None):
    """Prompt para Groq: solo evidencia estructurada redactada."""
    eventos = _eventos_pantalla(
        eventos if eventos is not None else _ULTIMOS, ia)
    resumen = [{"ia": e.get("ia"), "etiqueta": e.get("etiqueta"),
                "estado": e.get("estado"),
                "hallazgos": [redact(h) for h in e.get("hallazgos", [])],
                "beneficio": e.get("beneficio")} for e in eventos[-6:]]
    return redact(
        "Eres PrimeNodeX. Con esta evidencia redactada arma un plan "
        "humano paso a paso, sin inventar datos: "
        + json.dumps(resumen, ensure_ascii=False))


def _guardar_evento(ev, root):
    try:
        d = Path(root) / "logs"
        d.mkdir(parents=True, exist_ok=True)
        p = d / "colectivo_eventos.jsonl"
        with p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(ev, ensure_ascii=False) + "\n")
        os.chmod(p, 0o600)
    except Exception:
        pass


# BOOT-DOCTOR-PLAN-V1 estados del contrato -> estado del bus.
_ESTADO_RESULTADO = {
    "ok": "ok", "finding": "atencion", "error": "error",
    "not_validated": "no_validado", "not_installed": "no_validado",
    "permission_denied": "no_validado",
    "invalid_input": "no_validado", "timeout": "no_validado",
    "cancelled": "no_validado",
}


def _leer_resultado_contrato(base, action_id):
    """Lee logs/resultados/<action_id>.json y lo valida.

    HYGIENE-PNX-V1 generaliza el lector que estreno boot_doctor:
    solo se acepta scs.result/1 de pnx/<action_id> con estado
    conocido. Cualquier otra cosa devuelve None y el bus sigue con
    la clasificacion por texto de siempre: nunca se inventa un
    dictamen desde un archivo dudoso o viejo (run_one borra el
    anterior antes de ejecutar)."""
    try:
        ruta = Path(base) / "logs" / "resultados" / \
            (action_id + ".json")
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(datos, dict):
        return None
    if datos.get("schema") != "scs.result/1" \
            or datos.get("ia") != "pnx" \
            or datos.get("action_id") != action_id \
            or datos.get("status") not in _ESTADO_RESULTADO:
        return None
    evidencia = []
    for item in datos.get("evidence") or []:
        if not isinstance(item, dict):
            continue
        evidencia.append({
            "code": redact(item.get("code") or "")[:80],
            "severity": str(item.get("severity") or "info")[:16],
            "summary": redact(item.get("summary") or "")[:300],
            "detail": redact(item.get("detail") or "")[:300],
        })
    return {
        "status": datos["status"],
        "estado_bus": _ESTADO_RESULTADO[datos["status"]],
        "summary": redact(datos.get("summary") or "")[:300],
        "next_step": redact(datos.get("next_step") or "")[:300],
        "evidence": evidencia[:8],
        # Un hallazgo no es fallo confirmado: servicio lento
        # necesario o cache de APT atrasada. El plan lo dice.
        "precaucion_falso_positivo": datos["status"] == "finding",
        # ANALYZE-PNX-V1 frescura del resultado consumido.
        "timestamp": str(datos.get("timestamp") or "")[:40],
    }


def _leer_resultado_boot_doctor(base):
    return _leer_resultado_contrato(base, "pnx.boot_doctor")


def _leer_resultado_higiene(base):
    # HYGIENE-PNX-V1 misma validacion, action_id de higiene.
    return _leer_resultado_contrato(base, "pnx.cyber_hygiene")


def _leer_resultado_analyze(base):
    # ANALYZE-PNX-V1 misma validacion, action_id del resumen.
    return _leer_resultado_contrato(base, "pnx.analyze_system")


def _leer_resultado_disk(base):
    # DISK-PNX-V1 misma validacion, action_id de discos.
    return _leer_resultado_contrato(base, "pnx.disk_health")


def _base_scs():
    # ANALYZE-PNX-V1 core/pnx_bridge.py -> raiz de SCS.
    return Path(__file__).resolve().parent.parent


def preparar_resultado_analyze(base=None):
    """ANALYZE-PNX-V1 borra el resultado anterior del resumen.

    El boton Inicializar BIO-CHASSIS lo llama antes de correr:
    si esta corrida no llega a escribir, nunca se consume un
    JSON viejo como si fuera evidencia nueva."""
    raiz = Path(base) if base else _base_scs()
    try:
        (raiz / "logs" / "resultados" /
         "pnx.analyze_system.json").unlink(missing_ok=True)
    except Exception:
        pass


def registrar_tostadora(lineas, codigo=0, base=None):
    """ANALYZE-PNX-V1 evidencia de Inicializar al bus.

    La evidencia estructurada fresca manda (estado y hallazgos
    del JSON validado); sin JSON valido o con uno viejo, se
    clasifica el texto como antes y no se inventa dictamen.
    Devuelve (estado, evento)."""
    raiz = Path(base) if base else _base_scs()
    limpias = [redact(x) for x in (lineas or []) if x.strip()]
    resultado = _leer_resultado_analyze(raiz)
    fresco = False
    if resultado is not None:
        try:
            ruta = raiz / "logs" / "resultados" / \
                "pnx.analyze_system.json"
            edad = time.time() - ruta.stat().st_mtime
            fresco = -60 <= edad <= 900
        except Exception:
            fresco = False
    if resultado is not None and fresco:
        estado = resultado["estado_bus"]
        hallazgos = [
            ("%s — %s" % (e["summary"], e["detail"])).strip(" —")
            for e in resultado["evidence"]
            if e["severity"] in ("medium", "high")
            or e["code"].endswith("_unavailable")][:5]
        if estado == "ok":
            hallazgos = []
        elif not hallazgos and resultado["summary"]:
            hallazgos = [resultado["summary"]]
        ev = evento("pnx_tostadora", estado, hallazgos, codigo,
                    resultado=resultado)
        return estado, ev
    estado = classify(limpias, codigo)
    hallazgos = [x for x in limpias
                 if "[!!]" in x or "NO VALIDADO" in x
                 or "NO INSTALADO" in x
                 or "SIN PERMISO" in x][:5]
    ev = evento("pnx_tostadora", estado, hallazgos, codigo)
    return estado, ev


def preparar_resultado_disk(base=None):
    """DISK-PNX-V1 borra el resultado anterior de discos.

    Salud y el boton SMART completo lo llaman antes de correr:
    si esta corrida no llega a escribir, nunca se consume un
    JSON viejo como si fuera evidencia nueva. Tambien crea la
    carpeta como operador, para que el proceso elevado no la
    deje de root."""
    raiz = Path(base) if base else _base_scs()
    try:
        destino = (raiz / "logs" / "resultados" /
                   "pnx.disk_health.json")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.unlink(missing_ok=True)
    except Exception:
        pass


def registrar_discos(lineas, codigo=0, base=None):
    """DISK-PNX-V1 evidencia de discos/SMART al bus.

    La evidencia estructurada fresca manda (estado y hallazgos
    del JSON validado, tambien cuando lo escribio el proceso
    elevado y lo entrego al operador); sin JSON valido o con
    uno viejo, se clasifica el texto como antes y no se
    inventa dictamen. Devuelve (estado, evento)."""
    raiz = Path(base) if base else _base_scs()
    limpias = [redact(x) for x in (lineas or []) if x.strip()]
    resultado = _leer_resultado_disk(raiz)
    fresco = False
    if resultado is not None:
        try:
            ruta = raiz / "logs" / "resultados" / \
                "pnx.disk_health.json"
            edad = time.time() - ruta.stat().st_mtime
            fresco = -60 <= edad <= 900
        except Exception:
            fresco = False
    if resultado is not None and fresco:
        estado = resultado["estado_bus"]
        hallazgos = [
            ("%s — %s" % (e["summary"], e["detail"])).strip(" —")
            for e in resultado["evidence"]
            if e["severity"] in ("medium", "high")
            or e["code"].endswith("_unavailable")
            or e["code"].endswith("_not_installed")][:5]
        if estado == "ok":
            hallazgos = []
        elif not hallazgos and resultado["summary"]:
            hallazgos = [resultado["summary"]]
        ev = evento("pnx_discos", estado, hallazgos, codigo,
                    resultado=resultado)
        return estado, ev
    estado = classify(limpias, codigo)
    hallazgos = [x for x in limpias
                 if "[!!]" in x or "NO VALIDADO" in x
                 or "NO INSTALADO" in x
                 or "SIN PERMISO" in x][:5]
    ev = evento("pnx_discos", estado, hallazgos, codigo)
    return estado, ev


def run_one(clave, root=None, emit=None, timeout=None,
            runner=subprocess.run, usuario="", rol="",
            emitir_plan=True):
    emit = emit or (lambda line: None)
    c = _REG.get(clave)
    if not c:
        return evento(clave, "error",
                      ["[!!] NO VALIDADO: chequeo no registrado"], 3)
    if c[8] != "ninguna":
        # Sin dato declarado no corre ni ensucia logs.
        return evento(clave, "no_validado",
                      ["[..] NO VALIDADO: %s pide %s; se pide el dato "
                       "antes de correr." % (c[2], c[8])], 3)
    base = root_of(root)
    path = base / c[4]
    if not _LOCK.acquire(blocking=False):
        emit("[..] Ya hay un analisis en curso; espero turno para no "
             "saturar la tostadora.")
        return evento(clave, "no_validado",
                      ["[..] NO VALIDADO: otro analisis en curso"], 3)
    try:
        t0 = time.monotonic()
        emit("> %s | %s - %s" % (c[5], c[2], c[3]))
        reg = None
        try:
            from core.registro import registro_eventos as reg
            reg.script(path.name, "inicio", ia=c[1])
        except Exception:
            reg = None
        cmd = comando_para(clave, base)
        if cmd is None:
            lines = ["[..] NO INSTALADO: %s ausente en su ruta de "
                     "registro (%s)." % (path.name, c[4])]
            code = 3
        else:
            env = dict(os.environ, SCS_APP="1", SCS_ALLOW_IPINFO="0",
                       SCS_BASELINE_WRITE="0")
            # BOOT-DOCTOR-PLAN-V1 + HYGIENE-PNX-V1 los scripts
            # con contrato escriben su evidencia al archivo
            # interno; se borra el anterior para no consumir
            # nunca un resultado viejo si esta corrida no llega
            # a escribir.
            _acciones_resultado = {
                "pnx_arranque": "pnx.boot_doctor",
                "pnx_higiene": "pnx.cyber_hygiene",
                # ANALYZE-PNX-V1 resumen del chasis.
                "pnx_tostadora": "pnx.analyze_system",
                # DISK-PNX-V1 discos/SMART en Salud.
                "pnx_discos": "pnx.disk_health",
            }
            if clave in _acciones_resultado:
                _res = base / "logs" / "resultados" / \
                    (_acciones_resultado[clave] + ".json")
                try:
                    _res.parent.mkdir(parents=True, exist_ok=True)
                    _res.unlink(missing_ok=True)
                except Exception:
                    pass
                env["SCS_ROOT"] = str(base)
                env["SCS_RESULT_FILE"] = str(_res)
            try:
                proc = runner(cmd, capture_output=True, text=True,
                              timeout=timeout or int(c[9]),
                              stdin=subprocess.DEVNULL, env=env)
                lines = (proc.stdout + "\n" + proc.stderr).splitlines()
                code = proc.returncode
            except subprocess.TimeoutExpired:
                lines = ["[!!] Tiempo agotado; chequeo detenido."]
                code = 124
            except Exception as exc:
                lines = ["[..] ERROR: %s" % type(exc).__name__]
                code = 3
        clean = [redact(x) for x in lines if x.strip()]
        for line in clean:
            emit(line)
        estado = classify(clean, code)
        hallazgos = [x for x in clean
                     if "[!!]" in x or "NO VALIDADO" in x
                     or "NO INSTALADO" in x or "SIN PERMISO" in x][:5]
        resultado_contrato = None
        if clave in ("pnx_arranque", "pnx_higiene",
                     "pnx_tostadora", "pnx_discos") \
                and cmd is not None:
            # BOOT-DOCTOR-PLAN-V1 + HYGIENE-PNX-V1 +
            # ANALYZE-PNX-V1 + DISK-PNX-V1 la evidencia
            # estructurada manda: estado y hallazgos salen del
            # JSON validado, no de adivinar marcadores en la
            # terminal. Sin JSON valido, clasificacion de
            # siempre.
            _lector = {
                "pnx_arranque": _leer_resultado_boot_doctor,
                "pnx_higiene": _leer_resultado_higiene,
                "pnx_tostadora": _leer_resultado_analyze,
                "pnx_discos": _leer_resultado_disk,
            }[clave]
            resultado_contrato = _lector(base)
            if resultado_contrato is not None:
                estado = resultado_contrato["estado_bus"]
                hallazgos = [
                    ("%s — %s" % (e["summary"], e["detail"])).strip(" —")
                    for e in resultado_contrato["evidence"]
                    if e["severity"] in ("medium", "high")
                    or e["code"].endswith("_unavailable")][:5]
                if estado == "ok":
                    hallazgos = []
                elif not hallazgos and resultado_contrato["summary"]:
                    hallazgos = [resultado_contrato["summary"]]
        ev = evento(clave, estado, hallazgos, code,
                    (time.monotonic() - t0) * 1000, usuario, rol,
                    resultado=resultado_contrato)
        _guardar_evento(ev, base)
        if reg:
            try:
                reg.script(path.name,
                           "atencion" if estado == "atencion" else
                           "fin" if estado in ("ok", "no_validado")
                           else "error", ia=c[1])
            except Exception:
                pass
        if emitir_plan:
            for line in plan_pnx([ev]):
                emit(line)
        return ev
    finally:
        _LOCK.release()


def _prefs_path(root):
    return Path(root) / "config" / "kernel_prefs.json"


def leer_prefs(root=None):
    try:
        return json.loads(_prefs_path(root_of(root)).read_text(
            encoding="utf-8"))
    except Exception:
        return {}


def fondo_diario_si_toca(root=None, emit=None, hoy=None):
    """Opt-in PNX ligero: salud propia secuencial, silencio si sano."""
    base = root_of(root)
    prefs = leer_prefs(base)
    if not prefs.get("revision_diaria_opt_in"):
        return {"estado": "omitido", "motivo": "opt-in desactivado",
                "eventos": []}
    hoy = hoy or date.today().isoformat()
    if prefs.get("ultima_revision_diaria") == hoy:
        return {"estado": "omitido", "motivo": "ya hecha hoy",
                "eventos": []}
    eventos = [run_one(k, root=base, emit=emit, emitir_plan=False)
               for k in ("pnx_discos", "pnx_arranque", "pnx_higiene")]
    prefs["ultima_revision_diaria"] = hoy
    try:
        p = _prefs_path(base)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(prefs, indent=2, ensure_ascii=False),
                     encoding="utf-8")
    except Exception:
        pass
    estado = ("atencion" if any(
        e["estado"] in ("atencion", "error") for e in eventos) else "ok")
    return {"estado": estado, "eventos": eventos,
            "briefing": briefing(eventos)}


def analizar_engano(texto):
    """Compatibilidad: el análisis vive en transmit_deck."""
    return _modulo_engano_xnx().analizar_engano(texto)


def guardar_engano_redactado(texto, analisis, root=None):
    """Compatibilidad: guarda solo evidencia redactada local."""
    return _modulo_engano_xnx().guardar_engano_redactado(
        texto, analisis, root=root_of(root))


def _modulo_metadatos_xnx():
    # METADATOS-TRANSMIT-DECK-V1
    """Carga /metadatos desde transmit_deck; solo lectura local."""
    ruta = (_base_scs() / "TrinityOX" / "xnx" / "transmit_deck"
            / "scs_xnx_metadatos.py")
    spec = importlib.util.spec_from_file_location("scs_xnx_metadatos", ruta)
    if spec is None or spec.loader is None:
        raise ImportError("No se pudo cargar scs_xnx_metadatos.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def _modulo_payload_xnx():
    # PAYLOAD-LOCAL-V1
    """Carga /payload desde transmit_deck; archivo local, sin red."""
    ruta = (_base_scs() / "TrinityOX" / "xnx" / "transmit_deck"
            / "scs_xnx_payload.py")
    spec = importlib.util.spec_from_file_location("scs_xnx_payload", ruta)
    if spec is None or spec.loader is None:
        raise ImportError("No se pudo cargar scs_xnx_payload.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def _modulo_enlace_xnx():
    # ENLACE-ACTIVO-V1
    """Carga /enlace desde transmit_deck; red activa solo con confirmación."""
    ruta = (_base_scs() / "TrinityOX" / "xnx" / "transmit_deck"
            / "scs_xnx_enlace.py")
    spec = importlib.util.spec_from_file_location("scs_xnx_enlace", ruta)
    if spec is None or spec.loader is None:
        raise ImportError("No se pudo cargar scs_xnx_enlace.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


AYUDA = {
    "pnx": "Comandos: /salud /plan /discos /ayuda. /engaño lo delega a "
           "XentinelX, /malware a CypherX. Root nunca por chat.",
    "xnx": "Comandos XentinelX: /engaño <mensaje> analiza en local sin "
           "abrir enlaces · /comando <comando> lo audita sin ejecutarlo · "
           "/metadatos <ruta> revisa · /metadatos limpiar <ruta> copia limpia · "
           "/payload <ruta> inspecciona HTML/EML local · "
           "/enlace <url> audita con confirmación · "
           "/revisar · /apelar <motivo> · /ayuda. "
           "Atajos: /clear /historial /ampliar /reducir. Root nunca por chat.",
    "cpx": "Comandos: /estado /malware /persistencia /ayuda. Root "
           "nunca por chat: boton FIXER con doble confirmacion.",
}


def responder_comando(ia, mensaje, puede_ejecutar=True, root=None):
    texto = str(mensaje or "").strip()
    if not texto.startswith("/"):
        return None
    partes = texto.split(None, 1)
    cmd = partes[0].lower().lstrip("/")
    arg = partes[1] if len(partes) > 1 else ""
    cmd = {"engano": "engaño", "help": "ayuda"}.get(cmd, cmd)
    if cmd == "ayuda":
        return {"respuesta": AYUDA.get(ia, AYUDA["pnx"]), "delega": ia}
    if cmd == "engaño":
        return _modulo_engano_xnx().responder_engano(
            arg, ia=ia, root=root_of(root))
    if cmd == "comando":
        return _modulo_comando_xnx().responder_comando(
            arg, ia=ia, root=root_of(root))
    if cmd == "metadatos":
        return _modulo_metadatos_xnx().responder_metadatos(
            arg, ia=ia, root=root_of(root))
    if cmd == "payload":
        return _modulo_payload_xnx().responder_payload(
            arg, ia=ia, root=root_of(root))
    if cmd == "enlace":
        return _modulo_enlace_xnx().responder_enlace(
            arg, ia=ia, root=root_of(root))
    if cmd in ("salud", "plan", "discos"):
        if cmd == "salud" and not puede_ejecutar:
            return {"respuesta": "PrimeNodeX: tu rol observa; la salud "
                                 "la ejecuta RUNNER+. Mi plan sigue "
                                 "visible con /plan.", "delega": "pnx"}
        # PLAN-POR-PANTALLA-V3 /plan delega a PrimeNodeX:
        # solo su zona, sin pasos heredados todavia.
        return {"respuesta": "\n".join(
                    briefing(ia="pnx") + plan_pnx(ia="pnx")),
                "delega": "pnx",
                "accion": "pnx_salud" if cmd == "salud" else None}
    if cmd in ("estado", "malware", "persistencia"):
        return {"respuesta": "CypherX dictamina defensa. Ejecuta %s "
                             "desde su pantalla; root solo FIXER con "
                             "doble confirmacion, nunca por chat. "
                             "PrimeNodeX te da el plan despues." % cmd,
                "delega": "cpx", "accion": "cpx_" + cmd}
    if cmd in ("red", "tor"):
        return {"respuesta": "XentinelX revisa superficie, DNS y Tor "
                             "desde su pantalla. CypherX dictamina si "
                             "hay riesgo; PrimeNodeX traduce el plan.",
                "delega": "xnx", "accion": "xnx_" + cmd}
    if cmd in ("root", "contener", "lockdown"):
        return {"respuesta": "Root nunca por chat. CypherX propone y "
                             "FIXER confirma en su pantalla con pkexec.",
                "delega": "cpx"}
    return None
