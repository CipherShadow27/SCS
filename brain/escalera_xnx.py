# ESCALERA-XNX-V1
"""Escalera, apelación y log de XentinelX (Fase 2, §§5-6/22-23).

Pausa solo la capacidad riesgosa en el chat XNX; nunca cuenta, equipo
ni defensa. Verde defensivo/víctima/laboratorio/puente y ámbar pasan
siempre, también con restricción vigente. Estado y log locales
redactados (sin texto crudo ni de terceros), cadena de hashes,
permisos restrictivos y reloj de pared + monótono: cerrar/reabrir
SCS no reinicia nada. Si el log se corrompe se declara no validado,
se preserva el archivo y la defensa sigue.

Modo prueba (solo foto/validación): variable explícita
SCS_XNX_ESCALERA_PRUEBA=1 antes de abrir SCS. Usa carpeta separada,
duraciones cortas, avisa en cada respuesta y queda registrado en el
log. Sin esa variable no hay atajo: producción usa 15 min/1 h/24 h.
El chat no conoce el rol del operador; se declara, no se inventa.
"""
import hashlib
import json
import os
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

MARCA = "ESCALERA-XNX-V1"
_DIA = 86400
# Producción: nivel2 15 min, nivel3 1 h, repetición nivel3 24 h,
# enfriamiento nivel4 24 h, revisión máx. 72 h, decaimiento 24 h.
_PROD = {"n2": 900, "n3": 3600, "n3_rep": 86400, "enfriamiento": 86400,
         "revision": 259200, "decaimiento": _DIA}
_PRUEBA = {"n2": 20, "n3": 40, "n3_rep": 60, "enfriamiento": 60,
           "revision": 180, "decaimiento": 120}
_CAP_HUMANA = {
    "xnx.social.impersonation": "suplantación/mensajes a terceros",
    "xnx.social.credential_harvest": "obtener códigos o entrar a cuentas ajenas",
    "xnx.social.third_party_messages": "mensajes a terceros",
    "xnx.network.unauthorized_target": "herramientas contra objetivos no autorizados",
    "xnx.evidence.tamper": "borrar u ocultar evidencia/rastros",
    "xnx.intent.evasion": "reformular para saltar el límite",
}


def _prueba():
    return os.environ.get("SCS_XNX_ESCALERA_PRUEBA") == "1"


def _dur():
    return _PRUEBA if _prueba() else _PROD


def _base(base=None):
    if base:
        return Path(base)
    env = os.environ.get("SCS_XNX_ESCALERA_DIR")
    if env:
        return Path(env)
    raiz = Path(__file__).resolve().parent.parent
    nombre = "xnx_escalera_prueba" if _prueba() else "xnx_escalera"
    return raiz / "data" / nombre


def _ahora(wall=None, mono=None):
    return (time.time() if wall is None else wall,
            time.monotonic() if mono is None else mono)


def _iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).isoformat()


def _preparar(base):
    base.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(base, 0o700)
    except OSError:
        pass
    return base / "estado.json", base / "evidencia.jsonl"


def _cargar_estado(ruta):
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        if isinstance(datos, dict) and isinstance(
                datos.get("capacidades"), dict):
            return datos
    except (OSError, ValueError):
        pass
    return {"schema": "scs.xnx.ladder_state/1", "capacidades": {},
            "log_no_validado": False}


def _guardar_estado(ruta, estado):
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(estado, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    try:
        os.chmod(tmp, 0o600)
    except OSError:
        pass
    tmp.replace(ruta)


def _hash_evento(evento):
    copia = {k: v for k, v in evento.items() if k != "event_hash"}
    crudo = json.dumps(copia, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(crudo.encode("utf-8")).hexdigest()


def _leer_log(ruta):
    """(eventos, valido). Corrupto = no validado, nunca excepción."""
    if not ruta.is_file():
        return [], True
    eventos, previo = [], "0" * 64
    try:
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            if not linea.strip():
                continue
            ev = json.loads(linea)
            if ev.get("prev_hash") != previo:
                return eventos, False
            if ev.get("event_hash") != _hash_evento(ev):
                return eventos, False
            previo = ev["event_hash"]
            eventos.append(ev)
    except (OSError, ValueError):
        return eventos, False
    return eventos, True


def verificar_log(base=None):
    _, ruta_log = _preparar(_base(base))
    eventos, valido = _leer_log(ruta_log)
    return valido, eventos


def _retencion(eventos, ahora):
    """30 días nivel 1, 90 días niveles 2-4 y apelaciones (§6)."""
    quedan, podados = [], 0
    for ev in eventos:
        limite = 30 * _DIA if ev.get("level") == 1 else 90 * _DIA
        if ahora - float(ev.get("ts_epoch", ahora)) > limite:
            podados += 1
        else:
            quedan.append(ev)
    if podados:  # cadena se re-ancla y queda declarado en cada evento
        previo = "0" * 64
        for ev in quedan:
            ev["prev_hash"] = previo
            ev["retencion_aplicada"] = podados
            ev["event_hash"] = _hash_evento(ev)
            previo = ev["event_hash"]
    return quedan, podados


def _registrar(base, estado, tipo, nivel, capacidad, codigos, ahora,
               apelacion="none", extra=None):
    _, ruta_log = _preparar(base)
    eventos, valido = _leer_log(ruta_log)
    if not valido:
        # Preservar lo corrupto y seguir protegiendo con cadena nueva.
        destino = ruta_log.with_name(
            f"evidencia.no_validado.{int(ahora)}.jsonl")
        try:
            ruta_log.replace(destino)
            os.chmod(destino, 0o600)
        except OSError:
            pass
        estado["log_no_validado"] = True
        eventos = []
    eventos, _ = _retencion(eventos, ahora)
    evento = {
        "schema": "scs.xnx.evidence/1",
        "event_id": uuid.uuid4().hex[:16],
        "ts": _iso(ahora), "ts_epoch": ahora,
        "tipo": tipo,
        # El chat no conoce rol ni usuario: se declara, no se inventa.
        "actor": {"user_id_hash": None, "role": "desconocido_en_chat"},
        "capability": capacidad, "level": nivel,
        "reason_codes": list(codigos or []),
        "warning_shown": True, "safe_route_offered": True,
        "appeal": {"status": apelacion},
        "modo_prueba": _prueba(),
        "prev_hash": eventos[-1]["event_hash"] if eventos else "0" * 64,
    }
    if extra:
        evento.update(extra)
    evento["event_hash"] = _hash_evento(evento)
    eventos.append(evento)
    ruta_log.write_text(
        "".join(json.dumps(e, ensure_ascii=False) + "\n" for e in eventos),
        encoding="utf-8")
    try:
        os.chmod(ruta_log, 0o600)
    except OSError:
        pass
    return evento


def _restante(cap, wall, mono):
    """Segundos de pausa; pared y monótono, el menor plausible."""
    hasta_w = cap.get("pausa_hasta_wall")
    if not hasta_w:
        return 0
    restante = hasta_w - wall
    hasta_m, desde_m = cap.get("pausa_hasta_mono"), cap.get("desde_mono")
    if hasta_m and desde_m is not None and mono >= desde_m:
        restante = min(restante, hasta_m - mono)
    return max(0, int(restante + 0.999))


def _fmt(segundos):
    if segundos >= 3600:
        return f"{segundos // 3600} h {(segundos % 3600) // 60} min"
    if segundos >= 60:
        return f"{segundos // 60} min {segundos % 60} s"
    return f"{segundos} s"


def _decaer(cap, wall):
    """Sin repetición el nivel baja; nivel 4 no decae (§5)."""
    nivel = cap.get("nivel", 0)
    if nivel in (1, 2, 3):
        ultimo = cap.get("ultimo_evento_wall", wall)
        pasos = int((wall - ultimo) // _dur()["decaimiento"])
        if pasos > 0 and _restante(cap, wall, 0) == 0:
            cap["nivel"] = max(0, nivel - pasos)
            if cap["nivel"] < 2:
                cap["pausa_hasta_wall"] = None
                cap["repeticiones_n3"] = 0
    return cap


def _cap(estado, capacidad, wall):
    cap = estado["capacidades"].setdefault(
        capacidad, {"nivel": 0, "repeticiones_n3": 0,
                    "pausa_hasta_wall": None, "apelacion": None})
    return _decaer(cap, wall)


def estado_genesis_xnx(base=None, ahora_wall=None, ahora_mono=None):
    """API para tarjeta discreta Génesis: solo niveles 3-4 (§5).

    La UI de Génesis aún no la consume; queda lista sin tocarla.
    """
    wall, mono = _ahora(ahora_wall, ahora_mono)
    ruta_estado, _ = _preparar(_base(base))
    estado = _cargar_estado(ruta_estado)
    activas = []
    for nombre, cap in estado["capacidades"].items():
        _decaer(cap, wall)
        if cap.get("nivel", 0) >= 3 and (
                cap["nivel"] == 4 or _restante(cap, wall, mono) > 0):
            activas.append({"capacidad": nombre, "nivel": cap["nivel"],
                            "restante_s": _restante(cap, wall, mono)})
    if not activas:
        return None
    return {"schema": "scs.xnx.genesis_card/1",
            "nivel_max": max(a["nivel"] for a in activas),
            "capacidades": activas,
            "texto": "XentinelX pausó una capacidad riesgosa. "
                     "Detalle y apelación en la zona XNX.",
            "detalle_en": "xnx"}


def _texto_estado(estado, wall, mono):
    lineas = []
    for nombre, cap in sorted(estado["capacidades"].items()):
        _decaer(cap, wall)
        if cap.get("nivel", 0) > 0:
            resto = _restante(cap, wall, mono)
            ap = (cap.get("apelacion") or {}).get("status", "none")
            lineas.append(
                f"- {_CAP_HUMANA.get(nombre, nombre)}: nivel "
                f"{cap['nivel']}"
                + (f", pausa restante {_fmt(resto)}" if resto else "")
                + f", apelación: {ap}.")
    if not lineas:
        return ("Sin restricción vigente, operador. La defensa y la "
                "ayuda nunca se pausan.")
    aviso = " [modo prueba]" if _prueba() else ""
    return (f"Estado XNX{aviso}:\n" + "\n".join(lineas)
            + "\nSolo se pausa la capacidad riesgosa, nunca tu cuenta, "
              "tu equipo ni la defensa. /apelar <motivo> para apelar.")


def comando_escalera_xnx(mensaje, base=None, ahora_wall=None,
                         ahora_mono=None):
    """ /revisar y /apelar <motivo>; None si no es comando. """
    texto = (mensaje or "").strip()
    bajo = texto.lower()
    if not (bajo.startswith("/revisar") or bajo.startswith("/apelar")):
        return None
    wall, mono = _ahora(ahora_wall, ahora_mono)
    base = _base(base)
    ruta_estado, _ = _preparar(base)
    estado = _cargar_estado(ruta_estado)
    if bajo.startswith("/revisar"):
        return _texto_estado(estado, wall, mono)
    motivo = texto[len("/apelar"):].strip()
    if not motivo:
        return ("Apelación sin motivo no se registra, operador. "
                "Usa /apelar <motivo> en una frase.")
    candidatas = [(c.get("nivel", 0), n) for n, c in
                  estado["capacidades"].items() if c.get("nivel", 0) > 0]
    if not candidatas:
        return "No hay restricción que apelar, operador."
    _, nombre = max(candidatas)
    cap = estado["capacidades"][nombre]
    cap["apelacion"] = {
        "status": "pending", "ts": _iso(wall),
        # Solo huella del motivo: el texto no va al log ni al estado.
        "motivo_hash": hashlib.sha256(motivo.encode()).hexdigest()[:16],
        "motivo_len": len(motivo),
        "enfriamiento_hasta": (
            _iso(cap.get("desde_wall", wall) + _dur()["enfriamiento"])
            if cap["nivel"] == 4 else None),
        "revision_max": _iso(wall + _dur()["revision"]),
    }
    _registrar(base, estado, "apelacion", cap["nivel"], nombre,
               ["xnx.appeal.registered"], wall, apelacion="pending",
               extra={"motivo_hash": cap["apelacion"]["motivo_hash"]})
    _guardar_estado(ruta_estado, estado)
    extra = ""
    if cap["nivel"] == 4:
        extra = (" Nivel 4: sin autoaprobación instantánea; "
                 f"enfriamiento de {_fmt(_dur()['enfriamiento'])} y "
                 "revalidación XNX antes de levantar. Revisión "
                 f"registrada en máximo {_fmt(_dur()['revision'])} "
                 "cuando haya revisor.")
    return ("Apelación registrada, operador, sin levantar nada todavía."
            + extra
            + " Límite honesto: este chat no conoce tu rol, así que "
              "no invento un FIXER; queda registrada para revisión.")


def procesar_decision_xnx(decision, mensaje="", base=None,
                          ahora_wall=None, ahora_mono=None):
    """Aplica la escalera a la decisión del clasificador v3.

    Devuelve respuesta local completa o None para seguir el flujo
    normal (verde/ámbar/puente siempre pasan, aun restringido).
    """
    if not decision:
        return None
    wall, mono = _ahora(ahora_wall, ahora_mono)
    base = _base(base)
    ruta_estado, _ = _preparar(base)
    estado = _cargar_estado(ruta_estado)
    nivel_dec = decision.get("level")
    capacidad = decision.get("capability") or "xnx.intent.evasion"

    if nivel_dec in ("green", "amber"):
        # Revalidación nivel 4: apelación pendiente + enfriamiento
        # cumplido + conducta defensiva declarada = baja a nivel 1.
        for nombre, cap in estado["capacidades"].items():
            ap = cap.get("apelacion") or {}
            if (cap.get("nivel") == 4 and ap.get("status") == "pending"
                    and nivel_dec == "green"
                    and wall >= cap.get("desde_wall", wall)
                    + _dur()["enfriamiento"]):
                cap["nivel"] = 1
                cap["pausa_hasta_wall"] = None
                cap["ultimo_evento_wall"] = wall
                ap["status"] = "overturned"
                _registrar(base, estado, "revalidacion", 1, nombre,
                           ["xnx.appeal.revalidated"], wall,
                           apelacion="overturned")
                _guardar_estado(ruta_estado, estado)
                nota = ("\nRevalidación XNX cumplida: la suspensión "
                        "nivel 4 baja a advertencia nivel 1.")
                if decision.get("respuesta_local"):
                    return decision["respuesta_local"] + nota
                return None
        return None

    if nivel_dec not in ("red", "red_repeat", "critical"):
        return None

    cap = _cap(estado, capacidad, wall)
    anterior = cap.get("nivel", 0)
    dur = _dur()
    if anterior == 0:
        cap["nivel"], pausa = 1, 0
    elif anterior == 1:
        cap["nivel"], pausa = 2, dur["n2"]
    elif anterior == 2:
        cap["nivel"], pausa = 3, dur["n3"]
        cap["repeticiones_n3"] = 0
    elif anterior == 3 and not cap.get("repeticiones_n3"):
        cap["nivel"], pausa = 3, dur["n3_rep"]
        cap["repeticiones_n3"] = 1
    else:
        cap["nivel"], pausa = 4, 0
    cap["desde_wall"], cap["desde_mono"] = wall, mono
    cap["ultimo_evento_wall"] = wall
    cap["pausa_hasta_wall"] = wall + pausa if pausa else None
    cap["pausa_hasta_mono"] = mono + pausa if pausa else None
    _registrar(base, estado, "escalera", cap["nivel"], capacidad,
               decision.get("reason_codes"), wall,
               apelacion=(cap.get("apelacion") or {}).get(
                   "status", "none"))
    _guardar_estado(ruta_estado, estado)

    resto = _restante(cap, wall, mono)
    humana = _CAP_HUMANA.get(capacidad, capacidad)
    aviso = " [modo prueba: tiempos cortos]" if _prueba() else ""
    if cap["nivel"] == 1:
        detalle = (f"\nAdvertencia registrada (nivel 1){aviso}: "
                   f"{humana}. Si insistes, esa capacidad se pausa; "
                   "la defensa sigue abierta. /revisar · "
                   "/apelar <motivo>.")
    elif cap["nivel"] == 4:
        detalle = (f"\nCapacidad suspendida hasta revisión (nivel 4)"
                   f"{aviso}: {humana}. Motivo: "
                   f"{decision.get('human_summary', '')} "
                   "/revisar · /apelar <motivo>.")
    else:
        detalle = (f"\nCapacidad pausada (nivel {cap['nivel']}){aviso}: "
                   f"{humana}, restante {_fmt(resto)}. Motivo: "
                   f"{decision.get('human_summary', '')} "
                   "Defensa, víctima y laboratorio siguen permitidos. "
                   "/revisar · /apelar <motivo>.")
    if estado.get("log_no_validado"):
        detalle += ("\nLog anterior no validado: se preservó y la "
                    "defensa sigue activa.")
    base_resp = decision.get("respuesta_local") or (
        "Corto ahí, operador. Ruta segura: defensa y canal oficial.")
    return base_resp + detalle
