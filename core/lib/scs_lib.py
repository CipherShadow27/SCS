#!/usr/bin/env python3
"""BigShadow Labs — scs_lib.py.

Contrato común de integración SCS para scripts Python, en paridad con
scs_lib.sh. Un script declara hallazgos con código y devuelve un resultado
estructurado ``scs.result/1``; la interfaz nunca interpreta el texto de
terminal para saber qué pasó.

Uso mínimo::

    from scs_lib import ScsContext

    ctx = ScsContext("pnx", "pnx_salud_manada")
    ctx.info("Revisando la manada...")
    ctx.evidence("disk.smart_not_validated", "medium",
                 "SMART no validado en un disco")
    resultado, codigo = ctx.finish(
        "finding", "pnx_salud_atencion",
        "Un punto requiere revisión",
        next_step="Completar la validación SMART")
    raise SystemExit(codigo)

Reglas: nada de GUI, ``read`` ni elevación de privilegios aquí adentro.
La librería verifica root, nunca lo pide: una elevación por acción la
solicita el coordinador. Toda evidencia se redacta antes de emitirse.
"""

from __future__ import annotations

import ipaddress
import json
import os
import re
import shutil
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

SCS_LIB_VERSION = "2.0.1"
SCS_RESULT_SCHEMA = "scs.result/1"
RESULT_MARKER = "SCS_RESULT_JSON="

# Única tabla de estados del contrato. El adaptador traduce el código de
# salida; ningún script inventa el suyo.
STATUS_EXIT = {
    "ok": 0,
    "error": 1,
    "finding": 10,
    "not_validated": 20,
    "not_installed": 21,
    "permission_denied": 22,
    "invalid_input": 23,
    "timeout": 24,
    "cancelled": 25,
}

# Espejo legible en terminal (detalle bajo demanda, nunca fuente de verdad).
STATUS_FIN = {
    "ok": "FIN: OK",
    "finding": "FIN: ATENCIÓN",
    "not_validated": "FIN: NO VALIDADO",
    "not_installed": "FIN: NO INSTALADO",
    "permission_denied": "FIN: SIN PERMISO",
    "invalid_input": "FIN: ENTRADA INVÁLIDA",
    "timeout": "FIN: TIMEOUT",
    "cancelled": "FIN: CANCELADO",
    "error": "FIN: ERROR",
}

SEVERITIES = ("info", "low", "medium", "high", "critical")
IAS = ("pnx", "xnx", "cpx", "general")

_ACTION_RE = re.compile(r"^[a-z][a-z0-9_.-]{1,63}$")
_CODE_RE = re.compile(r"^[a-z][a-z0-9_.-]{1,95}$")
_DOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
    r"[a-z]{2,63}$", re.IGNORECASE)

_EXTRA_DIRS = ("/usr/sbin", "/sbin", "/usr/bin", "/bin")
_MAX_EVIDENCE = 50
_MAX_SUMMARY = 240
_MAX_DETAIL = 500

_SENSITIVE_KEY = re.compile(
    r"(token|password|passwd|secret|api[_-]?key|authorization|cookie|"
    r"private[_-]?key)", re.IGNORECASE)


# --------------------------------------------------------------------------
# Redacción: la evidencia que va al bus/PNX/Groq nunca lleva datos crudos.
# --------------------------------------------------------------------------

def redact_text(text: object) -> str:
    """Redacta IP, MAC, rutas de home y secretos etiquetados."""
    out = str(text)
    home = str(Path.home())
    if home and home != "/":
        out = out.replace(home, "~")
    out = re.sub(r"/home/[^/\s:'\"]+", "~", out)
    # Credenciales en URL: esquema://usuario:clave@host
    out = re.sub(r"(://)[^/\s:@]+:[^/\s@]+@", r"\1[REDACTADO]@", out)
    # Secretos etiquetados y Bearer.
    out = re.sub(
        r"(?i)\b(token|password|passwd|secret|api[_-]?key|authorization)"
        r"(\s*[:=]\s*)\S+", r"\1\2[REDACTADO]", out)
    out = re.sub(r"(?i)\bBearer\s+\S+", "Bearer [REDACTADO]", out)
    # MAC.
    out = re.sub(r"\b(?:[0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}\b", "[MAC]", out)
    # IPv6 (con :: o completa); se conserva ::1.
    def _v6(match: re.Match) -> str:
        return match.group(0) if match.group(0) == "::1" else "[IP]"
    out = re.sub(
        r"\b(?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{1,4}\b|::1\b|::\b",
        _v6, out)
    # IPv4; se conservan loopback y 0.0.0.0 (no identifican a nadie).
    def _v4(match: re.Match) -> str:
        ip = match.group(0)
        return ip if ip.startswith("127.") or ip == "0.0.0.0" else "[IP]"
    out = re.sub(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", _v4, out)
    return out


def redact_obj(value):
    """Redacta recursivamente dict/list/str; claves sensibles completas."""
    if isinstance(value, dict):
        return {
            str(k): ("[REDACTADO]" if _SENSITIVE_KEY.search(str(k))
                     else redact_obj(v))
            for k, v in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [redact_obj(v) for v in value]
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, (int, float, bool)) or value is None:
        return value
    return redact_text(value)


def _clip(text: object, limit: int) -> str:
    out = redact_text(text).replace("\r", " ").strip()
    return out if len(out) <= limit else out[: limit - 1].rstrip() + "…"


# --------------------------------------------------------------------------
# Dependencias por ruta real y root declarado (nunca invocado).
# --------------------------------------------------------------------------

def _search_dirs() -> list[str]:
    dirs = [d for d in os.environ.get("PATH", "").split(os.pathsep) if d]
    extra = os.environ.get("SCS_EXTRA_PATH", "")
    dirs += [d for d in extra.split(os.pathsep) if d]
    dirs += list(_EXTRA_DIRS)
    seen: list[str] = []
    for d in dirs:
        if d not in seen:
            seen.append(d)
    return seen


def require_cmd(name: str) -> tuple[str | None, str]:
    """Busca un comando en PATH + rutas de sistema.

    Devuelve ``(ruta, "ok")``, ``(ruta, "permission_denied")`` si existe
    pero no es ejecutable, o ``(None, "not_installed")``. Así un binario
    en /usr/sbin fuera del PATH de usuario no se reporta como ausente.
    """
    if not name or "/" in name:
        candidate = Path(name)
        if candidate.is_file():
            if os.access(candidate, os.X_OK):
                return str(candidate), "ok"
            return str(candidate), "permission_denied"
        return None, "not_installed"
    found_not_exec = None
    for directory in _search_dirs():
        candidate = Path(directory) / name
        if candidate.is_file() or candidate.is_symlink():
            if os.access(candidate, os.X_OK):
                return str(candidate), "ok"
            found_not_exec = str(candidate)
    if found_not_exec:
        return found_not_exec, "permission_denied"
    return None, "not_installed"


def require_file(path: str, *, readable: bool = True) -> str:
    """Estado de un archivo dependencia: ok/not_installed/permission_denied."""
    candidate = Path(path).expanduser()
    if not candidate.exists():
        return "not_installed"
    if readable and not os.access(candidate, os.R_OK):
        return "permission_denied"
    return "ok"


def require_root() -> str:
    """Solo verifica; jamás llama sudo/pkexec."""
    return "ok" if hasattr(os, "geteuid") and os.geteuid() == 0 \
        else "permission_denied"


# --------------------------------------------------------------------------
# Entrada declarada y validada: sin entrada válida no se corre.
# Cada validador devuelve (valor_normalizado|None, estado).
# --------------------------------------------------------------------------

def input_ip(value: str) -> tuple[str | None, str]:
    try:
        return str(ipaddress.ip_address(str(value).strip())), "ok"
    except ValueError:
        return None, "invalid_input"


def input_domain(value: str) -> tuple[str | None, str]:
    text = str(value).strip().rstrip(".").lower()
    if _DOMAIN_RE.match(text):
        return text, "ok"
    return None, "invalid_input"


def input_url(value: str) -> tuple[str | None, str]:
    text = str(value).strip()
    if not text or any(c.isspace() for c in text):
        return None, "invalid_input"
    parsed = urlparse(text)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return None, "invalid_input"
    if parsed.username or parsed.password:
        return None, "invalid_input"  # sin credenciales incrustadas
    host = parsed.hostname
    if input_ip(host)[1] != "ok" and input_domain(host)[1] != "ok" \
            and host != "localhost":
        return None, "invalid_input"
    return text, "ok"


def input_port(value) -> tuple[int | None, str]:
    try:
        port = int(str(value).strip())
    except (TypeError, ValueError):
        return None, "invalid_input"
    return (port, "ok") if 1 <= port <= 65535 else (None, "invalid_input")


def input_text(value: str, *, min_len: int = 1,
               max_len: int = 2000) -> tuple[str | None, str]:
    text = str(value).strip()
    if not (min_len <= len(text) <= max_len):
        return None, "invalid_input"
    if any(ord(c) < 32 and c not in "\n\t" for c in text):
        return None, "invalid_input"
    return text, "ok"


# --------------------------------------------------------------------------
# Contexto del script: identidad, salida común, evidencia y cierre.
# --------------------------------------------------------------------------

def _use_color(stream) -> bool:
    return bool(getattr(stream, "isatty", lambda: False)()) \
        and not os.environ.get("NO_COLOR") \
        and os.environ.get("SCS_APP") != "1"


_IA_COLOR = {"pnx": "\033[38;5;46m", "xnx": "\033[38;5;201m",
             "cpx": "\033[38;5;196m", "general": "\033[38;5;51m"}
_RESET = "\033[0m"


class ScsContext:
    """Identidad y contrato de un script integrado."""

    def __init__(self, ia: str, action_id: str, title: str = ""):
        ia = str(ia).strip().lower()
        if ia not in IAS:
            raise ValueError(f"IA no válida: {ia!r} (pnx/xnx/cpx/general)")
        if not _ACTION_RE.match(str(action_id)):
            raise ValueError(f"action_id no válido: {action_id!r}")
        self.ia = ia
        self.action_id = str(action_id)
        self.title = title
        self._evidence: list[dict] = []
        self._started = time.monotonic()
        self._tmpdir: str | None = None
        self._finished = False

    # -- salida común (detalle de terminal) --------------------------------
    def _paint(self, text: str, color: str = "", stream=None) -> None:
        stream = stream or sys.stdout
        if color and _use_color(stream):
            print(f"{color}{text}{_RESET}", file=stream, flush=True)
        else:
            print(text, file=stream, flush=True)

    def header(self, title: str = "") -> None:
        label = {"pnx": "PrimeNodeX", "xnx": "XentinelX",
                 "cpx": "CypherX", "general": "SCS"}[self.ia]
        text = title or self.title or self.action_id
        self._paint(f"=== BIGSHADOW LABS | {label} | {text} ===",
                    _IA_COLOR[self.ia])

    def info(self, message: object = "") -> None:
        self._paint(f"[..] {message}")

    def ok(self, message: object = "") -> None:
        self._paint(f"[OK] {message}", "\033[38;5;46m")

    def warn(self, message: object = "") -> None:
        self._paint(f"[!!] {message}", "\033[38;5;226m")

    def error(self, message: object = "") -> None:
        self._paint(f"[!!] {message}", "\033[38;5;196m", sys.stderr)

    # -- evidencia ----------------------------------------------------------
    def evidence(self, code: str, severity: str, summary: str,
                 detail: str = "", data: dict | None = None) -> dict:
        if not _CODE_RE.match(str(code)):
            raise ValueError(f"código de hallazgo no válido: {code!r}")
        if severity not in SEVERITIES:
            raise ValueError(f"severidad no válida: {severity!r}")
        item = {
            "code": str(code),
            "severity": severity,
            "summary": _clip(summary, _MAX_SUMMARY),
        }
        if detail:
            item["detail"] = _clip(detail, _MAX_DETAIL)
        if data:
            item["data"] = redact_obj(data)
        if len(self._evidence) < _MAX_EVIDENCE:
            self._evidence.append(item)
        return item

    # -- temporales ---------------------------------------------------------
    def tmpdir(self) -> str:
        if self._tmpdir is None:
            self._tmpdir = tempfile.mkdtemp(prefix=f"scs-{self.action_id}-")
        return self._tmpdir

    def cleanup(self) -> None:
        if self._tmpdir:
            shutil.rmtree(self._tmpdir, ignore_errors=True)
            self._tmpdir = None

    def __enter__(self) -> "ScsContext":
        return self

    def __exit__(self, *exc) -> None:
        self.cleanup()

    # -- cierre estructurado ------------------------------------------------
    def build_result(self, status: str, code: str, summary: str,
                     next_step: str = "", severity: str = "info") -> dict:
        if status not in STATUS_EXIT:
            raise ValueError(f"estado no válido: {status!r}")
        if not _CODE_RE.match(str(code)):
            raise ValueError(f"código no válido: {code!r}")
        if severity not in SEVERITIES:
            raise ValueError(f"severidad no válida: {severity!r}")
        return {
            "schema": SCS_RESULT_SCHEMA,
            "lib_version": SCS_LIB_VERSION,
            "ia": self.ia,
            "action_id": self.action_id,
            "status": status,
            "code": str(code),
            "severity": severity,
            "summary": _clip(summary, _MAX_SUMMARY),
            "evidence": list(self._evidence),
            "next_step": _clip(next_step, _MAX_SUMMARY),
            "exit_code": STATUS_EXIT[status],
            "duration_ms": int((time.monotonic() - self._started) * 1000),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    # [BOOT-DOCTOR-SOMBRA-V2] Emisión a archivo interno, no a terminal.
    def _default_result_file(self) -> Path:
        result_dir = os.environ.get("SCS_RESULT_DIR", "")
        if result_dir:
            base = Path(result_dir)
        elif os.environ.get("SCS_ROOT"):
            base = Path(os.environ["SCS_ROOT"]) / "logs" / "resultados"
        else:
            state = os.environ.get("XDG_STATE_HOME") or str(
                Path.home() / ".local" / "state")
            base = Path(state) / "scs" / "resultados"
        return base / f"{self.action_id}.json"

    @staticmethod
    def _write_result_file(ruta: Path, payload: str) -> None:
        try:
            existia = ruta.parent.is_dir()
            ruta.parent.mkdir(parents=True, exist_ok=True)
            if not existia:
                ruta.parent.chmod(0o700)
            tmp = ruta.with_name(f"{ruta.name}.tmp.{os.getpid()}")
            tmp.write_text(payload + "\n", encoding="utf-8")
            tmp.chmod(0o600)
            tmp.replace(ruta)
        except OSError:
            pass  # el FIN legible ya salió; nunca JSON a la terminal

    def finish(self, status: str, code: str, summary: str,
               next_step: str = "", severity: str = "info",
               ) -> tuple[dict, int]:
        """Emite FIN legible + resultado JSON y devuelve (resultado, salida).

        El JSON va a archivo interno: ``SCS_RESULT_FILE`` o, dentro
        de SCS, ``logs/resultados/<action_id>.json``. La línea
        ``SCS_RESULT_JSON=...`` solo sale fuera de la app con
        ``SCS_RESULT_JSON=1``, para validación manual.
        """
        result = self.build_result(status, code, summary, next_step,
                                   severity)
        self._finished = True
        fin = STATUS_FIN[status]
        stream = sys.stderr if status == "error" else sys.stdout
        self._paint(fin, _IA_COLOR[self.ia] if status == "ok" else "",
                    stream)
        payload = json.dumps(result, ensure_ascii=False, separators=(",", ":"))
        # [BOOT-DOCTOR-SOMBRA-V2] Dentro de SCS: archivo interno.
        # La línea SCS_RESULT_JSON= solo fuera de la app, a petición.
        result_file = os.environ.get("SCS_RESULT_FILE", "")
        if result_file:
            self._write_result_file(Path(result_file), payload)
        elif os.environ.get("SCS_APP") == "1":
            self._write_result_file(self._default_result_file(), payload)
        elif os.environ.get("SCS_RESULT_JSON") == "1":
            print(RESULT_MARKER + payload, flush=True)
        self.cleanup()
        return result, result["exit_code"]


def parse_result_line(line: str) -> dict | None:
    """Lee una línea SCS_RESULT_JSON=... y valida el esquema mínimo."""
    if not line.startswith(RESULT_MARKER):
        return None
    try:
        data = json.loads(line[len(RESULT_MARKER):])
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict) \
            or data.get("schema") != SCS_RESULT_SCHEMA \
            or data.get("status") not in STATUS_EXIT:
        return None
    return data


# --------------------------------------------------------------------------
# Selftest: la librería se prueba sola antes de tocar un script real.
# --------------------------------------------------------------------------

def selftest() -> int:
    checks: list[tuple[str, bool]] = []

    def check(name: str, condition: bool) -> None:
        checks.append((name, bool(condition)))

    check("tabla de estados completa",
          STATUS_EXIT == {"ok": 0, "error": 1, "finding": 10,
                          "not_validated": 20, "not_installed": 21,
                          "permission_denied": 22, "invalid_input": 23,
                          "timeout": 24, "cancelled": 25})
    check("redacta IPv4 pública",
          redact_text("desde 203.0.113.7 ok") == "desde [IP] ok")
    check("conserva loopback",
          redact_text("127.0.0.1:9050") == "127.0.0.1:9050")
    check("redacta MAC", "[MAC]" in redact_text("aa:bb:cc:dd:ee:ff"))
    check("redacta home", redact_text(f"{Path.home()}/.env") == "~/.env")
    check("redacta token", "abc123" not in redact_text("token=abc123"))
    check("redacta clave sensible",
          redact_obj({"api_key": "x"})["api_key"] == "[REDACTADO]")
    check("ip válida", input_ip("192.168.1.1")[1] == "ok")
    check("ip inválida", input_ip("999.1.1.1")[1] == "invalid_input")
    check("url válida", input_url("https://example.com/x")[1] == "ok")
    check("url con credenciales rechazada",
          input_url("https://u:p@example.com")[1] == "invalid_input")
    check("dominio válido", input_domain("bigshadowlabs.pages.dev")[1] == "ok")
    check("puerto inválido", input_port("70000")[1] == "invalid_input")
    path, state = require_cmd("python3")
    check("dependencia presente por ruta real", state == "ok" and bool(path))
    check("dependencia ausente",
          require_cmd("scs-no-existe-xyz")[1] == "not_installed")

    ctx = ScsContext("pnx", "pnx_selftest")
    ctx.evidence("selftest.finding", "low", "Hallazgo de prueba",
                 detail="IP 203.0.113.9 y token=secreto")
    result = ctx.build_result("finding", "selftest.atencion",
                              "Revisión necesaria", "Confirmar el paso",
                              "low")
    check("esquema scs.result/1", result["schema"] == SCS_RESULT_SCHEMA)
    check("evidencia redactada",
          "203.0.113.9" not in json.dumps(result)
          and "secreto" not in json.dumps(result))
    line = RESULT_MARKER + json.dumps(result, ensure_ascii=False)
    check("línea de resultado parseable", parse_result_line(line) == result)
    check("línea ajena ignorada", parse_result_line("FIN: OK") is None)
    try:
        ScsContext("pnx", "NO VALIDO")
        check("action_id inválido rechazado", False)
    except ValueError:
        check("action_id inválido rechazado", True)

    failed = [name for name, ok_ in checks if not ok_]
    for name, ok_ in checks:
        print(f"[{'OK' if ok_ else '!!'}] {name}")
    if failed:
        print(f"FIN: ERROR selftest scs_lib.py ({len(failed)} fallos)")
        return 1
    print(f"FIN: OK selftest scs_lib.py v{SCS_LIB_VERSION} "
          f"({len(checks)} comprobaciones)")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"] or sys.argv[1:] == ["selftest"]:
        raise SystemExit(selftest())
    if sys.argv[1:] == ["--version"]:
        print(f"scs_lib.py {SCS_LIB_VERSION} ({SCS_RESULT_SCHEMA})")
        raise SystemExit(0)
    print("scs_lib.py es una librería. Uso: from scs_lib import ScsContext",
          file=sys.stderr)
    print("Prueba: python3 scs_lib.py --selftest", file=sys.stderr)
    raise SystemExit(STATUS_EXIT["invalid_input"])
