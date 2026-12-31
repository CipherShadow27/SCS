#!/usr/bin/env bash
# ============================================================
#  BIGSHADOW LABS — scs_lib.sh  v2.0.0
#  Librería general bash de SCS, en paridad con scs_lib.py.
#  Contrato de integración scs.result/1: el script declara
#  hallazgos con código y cierra con un resultado estructurado;
#  la interfaz nunca interpreta el texto de terminal.
#
#  Uso:
#    source /ruta/a/scs_lib.sh
#    scs_init pnx pnx_salud_manada "Salud de la manada"
#    scs_info "Revisando la manada..."
#    scs_evidence disk.smart_not_validated medium "SMART no validado"
#    scs_finish finding pnx_salud_atencion "Un punto requiere revisión" \
#               "Completar la validación SMART" medium
#    exit $?
#
#  Reglas SCS:
#  - Segura con set -u; cargarla dos veces no rompe nada.
#  - Colores solo con tty real, sin NO_COLOR y fuera de la app.
#    En SCS_APP=1 la salida va en texto plano, sin ANSI.
#  - Nada de read, clear, GUI, notify-send, sudo ni pkexec aquí.
#    scs_require_root solo verifica; la elevación la pide el
#    coordinador, una por acción.
#  - Toda evidencia se redacta antes de emitirse.
#
#  Estados y códigos de salida (única tabla del contrato):
#    ok 0 · error 1 · finding 10 · not_validated 20
#    not_installed 21 · permission_denied 22 · invalid_input 23
#    timeout 24 · cancelled 25
# ============================================================

# --- Guardia: cargar una sola vez -------------------------------------------
if [[ -n "${SCS_LIB_LOADED:-}" ]]; then
  return 0 2>/dev/null || exit 0
fi
SCS_LIB_LOADED=1
SCS_LIB_VERSION="2.0.1"
SCS_RESULT_SCHEMA="scs.result/1"

# --- Estado del script (lo fija scs_init) ------------------------------------
SCS_IA="${SCS_IA:-general}"
SCS_ACTION_ID="${SCS_ACTION_ID:-sin_declarar}"
SCS_IDENTITY_DECLARED=0
if [[ "$SCS_ACTION_ID" != "sin_declarar" ]]; then
  SCS_IDENTITY_DECLARED=1
fi
SCS_TITLE="${SCS_TITLE:-}"
SCS_EVIDENCE_JSON=""          # objetos JSON separados por coma, ya redactados
SCS_EVIDENCE_COUNT=0
SCS_TMPDIR=""
SCS_CMD_PATH=""
SCS_INPUT_VALUE=""
SCS_START_EPOCH="${EPOCHSECONDS:-0}"

# --- Colores canónicos con prefijo (los alias viejos van al final) ----------
_scs_color_code() {
  # Color solo con tty real, sin NO_COLOR y fuera de la app. Se evalúa en
  # cada llamada: cambiar SCS_APP después de cargar también se respeta.
  if [[ ! -t 1 || -n "${NO_COLOR:-}" || "${SCS_APP:-0}" == "1" ]]; then
    printf ''
    return 0
  fi
  case "${1:-}" in
    pnx|green)   printf '\033[38;5;46m' ;;
    xnx|magenta) printf '\033[38;5;201m' ;;
    cpx|red)     printf '\033[38;5;196m' ;;
    yellow)      printf '\033[38;5;226m' ;;
    cyan)        printf '\033[38;5;51m' ;;
    *)           printf '' ;;
  esac
}

_scs_paint() {
  # _scs_paint <color> <texto> ; texto siempre con printf %s (sin echo -e).
  local color
  color="$(_scs_color_code "${1:-}")"
  if [[ -n "$color" ]]; then
    printf '%s%s\033[0m\n' "$color" "${2:-}"
  else
    printf '%s\n' "${2:-}"
  fi
}

# --- Redacción ----------------------------------------------------------------
scs_redact() {
  # Redacta IP, MAC, rutas de home y secretos etiquetados. Imprime el texto.
  local text="${1:-}"
  if [[ -n "${HOME:-}" && "$HOME" != "/" ]]; then
    text="${text//$HOME/~}"
  fi
  printf '%s' "$text" | sed -E \
    -e 's#/home/[^/[:space:]:"]+#~#g' \
    -e 's#(://)[^/[:space:]:@]+:[^/[:space:]@]+@#\1[REDACTADO]@#g' \
    -e 's#\b([Tt]oken|[Pp]assword|[Pp]asswd|[Ss]ecret|[Aa]pi[_-]?[Kk]ey|[Aa]uthorization)([[:space:]]*[:=][[:space:]]*)[^[:space:]]+#\1\2[REDACTADO]#g' \
    -e 's#\b[Bb]earer[[:space:]]+[^[:space:]]+#Bearer [REDACTADO]#g' \
    -e 's#\b([0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}\b#[MAC]#g' \
    -e 's#\b([0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{1,4}\b#[IP]#g' \
    -e 's#\b127\.([0-9]{1,3})\.([0-9]{1,3})\.([0-9]{1,3})\b#__SCS127_\1_\2_\3__#g' \
    -e 's#\b0\.0\.0\.0\b#__SCS_ANY__#g' \
    -e 's#\b(25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])(\.(25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9]?[0-9])){3}\b#[IP]#g' \
    -e 's#__SCS127_([0-9]{1,3})_([0-9]{1,3})_([0-9]{1,3})__#127.\1.\2.\3#g' \
    -e 's#__SCS_ANY__#0.0.0.0#g'
  # Loopback (127.x, incluido el stub DNS 127.0.0.53) y 0.0.0.0 se
  # protegen antes de redactar y se restauran después: no identifican.
}

_scs_clip() {
  # Recorta a N caracteres tras redactar y aplanar saltos de línea.
  local text limit="${2:-240}"
  text="$(scs_redact "${1:-}")"
  text="${text//$'\r'/ }"
  text="${text//$'\n'/ }"
  if (( ${#text} > limit )); then
    text="${text:0:limit-1}…"
  fi
  printf '%s' "$text"
}

# --- Escape JSON probado por fixture (sin depender de python3) ---------------
_scs_json_escape() {
  local text="${1:-}" out="" ch code i
  local LC_ALL=C
  for (( i=0; i<${#text}; i++ )); do
    ch="${text:i:1}"
    case "$ch" in
      '"')  out+='\"' ;;
      '\')  out+='\\' ;;
      $'\n') out+='\n' ;;
      $'\r') out+='\r' ;;
      $'\t') out+='\t' ;;
      $'\b') out+='\b' ;;
      $'\f') out+='\f' ;;
      *)
        printf -v code '%d' "'$ch"
        if (( code < 32 )); then
          printf -v ch '\\u%04x' "$code"
        fi
        out+="$ch"
        ;;
    esac
  done
  printf '%s' "$out"
}

# --- Identidad ------------------------------------------------------------------
scs_init() {
  # scs_init <pnx|xnx|cpx|general> <action_id> [título]
  local ia="${1:-}" action="${2:-}"
  case "$ia" in
    pnx|xnx|cpx|general) ;;
    *) scs_error "IA no válida: ${ia:-<vacía>} (pnx/xnx/cpx/general)"; return 23 ;;
  esac
  if [[ ! "$action" =~ ^[a-z][a-z0-9_.-]{1,63}$ ]]; then
    scs_error "action_id no válido: ${action:-<vacío>}"
    return 23
  fi
  SCS_IA="$ia"
  SCS_ACTION_ID="$action"
  SCS_IDENTITY_DECLARED=1
  SCS_TITLE="${3:-}"
  SCS_EVIDENCE_JSON=""
  SCS_EVIDENCE_COUNT=0
  SCS_START_EPOCH="${EPOCHSECONDS:-0}"
  return 0
}

_scs_ia_label() {
  case "${1:-$SCS_IA}" in
    pnx) printf 'PrimeNodeX' ;;
    xnx) printf 'XentinelX' ;;
    cpx) printf 'CypherX' ;;
    *)   printf 'SCS' ;;
  esac
}

# --- Salida común canónica (una sola familia; el resto son alias) -------------
scs_info()  { printf '[..] %s\n' "${1:-}"; }
scs_ok()    { _scs_paint green "[OK] ${1:-}"; }
scs_warn()  { _scs_paint yellow "[!!] ${1:-}"; }
scs_error() { _scs_paint red "[!!] ${1:-}" >&2; }
scs_atencion()    { scs_warn "${1:-}"; }
scs_no_validado() { printf '[..] NO VALIDADO: %s\n' "${1:-}"; }

scs_header() {
  # scs_header [título]  ·  compatibilidad: scs_header "XentinelX" "script.sh"
  local title="${1:-$SCS_TITLE}" ia="$SCS_IA"
  case "${1:-}" in
    PrimeNodeX) ia=pnx; title="${2:-$SCS_TITLE}" ;;
    XentinelX)  ia=xnx; title="${2:-$SCS_TITLE}" ;;
    CypherX)    ia=cpx; title="${2:-$SCS_TITLE}" ;;
  esac
  [[ -z "$title" ]] && title="$SCS_ACTION_ID"
  _scs_paint "$ia" "=== BIGSHADOW LABS | $(_scs_ia_label "$ia") | $title ==="
}

scs_banner() {
  # scs_banner <agente> <script> <título> — sin caja de ancho fijo que romper.
  local titulo="${3:-${1:-}}"
  scs_header "$titulo"
}

# --- Evidencia ------------------------------------------------------------------
scs_evidence() {
  # scs_evidence <codigo> <severidad> <resumen> [detalle]
  local code="${1:-}" severity="${2:-info}" summary="${3:-}" detail="${4:-}"
  if [[ ! "$code" =~ ^[a-z][a-z0-9_.-]{1,95}$ ]]; then
    scs_error "Código de hallazgo no válido: ${code:-<vacío>}"
    return 23
  fi
  case "$severity" in
    info|low|medium|high|critical) ;;
    *) scs_error "Severidad no válida: $severity"; return 23 ;;
  esac
  (( SCS_EVIDENCE_COUNT >= 50 )) && return 0
  local item
  item="{\"code\":\"$(_scs_json_escape "$code")\",\"severity\":\"$severity\",\"summary\":\"$(_scs_json_escape "$(_scs_clip "$summary" 240)")\""
  if [[ -n "$detail" ]]; then
    item+=",\"detail\":\"$(_scs_json_escape "$(_scs_clip "$detail" 500)")\""
  fi
  item+="}"
  if [[ -n "$SCS_EVIDENCE_JSON" ]]; then
    SCS_EVIDENCE_JSON+=",$item"
  else
    SCS_EVIDENCE_JSON="$item"
  fi
  SCS_EVIDENCE_COUNT=$(( SCS_EVIDENCE_COUNT + 1 ))
  return 0
}

# --- Dependencias por ruta real ---------------------------------------------------
scs_require_cmd() {
  # Busca en PATH + SCS_EXTRA_PATH + /usr/sbin /sbin /usr/bin /bin.
  # Deja la ruta en SCS_CMD_PATH. Devuelve 0, 21 (no instalado) o
  # 22 (existe pero no es ejecutable). Un binario en /usr/sbin fuera del
  # PATH de usuario nunca se reporta como ausente.
  local name="${1:-}" dir candidate found=""
  SCS_CMD_PATH=""
  [[ -z "$name" ]] && return 23
  if [[ "$name" == */* ]]; then
    if [[ -f "$name" ]]; then
      SCS_CMD_PATH="$name"
      [[ -x "$name" ]] && return 0
      return 22
    fi
    return 21
  fi
  local dirs="${PATH:-}:${SCS_EXTRA_PATH:-}:/usr/sbin:/sbin:/usr/bin:/bin"
  local IFS=':'
  for dir in $dirs; do
    [[ -z "$dir" ]] && continue
    candidate="$dir/$name"
    if [[ -f "$candidate" || -L "$candidate" ]]; then
      if [[ -x "$candidate" ]]; then
        SCS_CMD_PATH="$candidate"
        return 0
      fi
      found="$candidate"
    fi
  done
  if [[ -n "$found" ]]; then
    SCS_CMD_PATH="$found"
    return 22
  fi
  return 21
}

scs_require_file() {
  # 0 ok · 21 no existe · 22 existe sin permiso de lectura.
  local path="${1:-}"
  [[ -z "$path" ]] && return 23
  [[ -e "$path" ]] || return 21
  [[ -r "$path" ]] || return 22
  return 0
}

scs_require_root() {
  # Solo verifica; jamás llama sudo/pkexec.
  [[ "${EUID:-$(id -u)}" -eq 0 ]] && return 0
  return 22
}

# --- Entrada declarada y validada --------------------------------------------------
# Sin entrada válida no se corre y no se ensucia el log: devuelven 23 y el
# valor normalizado queda en SCS_INPUT_VALUE.
scs_input_ip() {
  local value="${1:-}" o1 o2 o3 o4 extra
  SCS_INPUT_VALUE=""
  if [[ "$value" == *:* ]]; then
    # IPv6: grupos hexadecimales y ::, sin caracteres ajenos.
    if [[ "$value" =~ ^[0-9a-fA-F:]+$ && "$value" != *:::* ]]; then
      SCS_INPUT_VALUE="$value"
      return 0
    fi
    return 23
  fi
  IFS='.' read -r o1 o2 o3 o4 extra <<< "$value"
  if [[ -n "${extra:-}" ]]; then return 23; fi
  local octet
  for octet in "${o1:-}" "${o2:-}" "${o3:-}" "${o4:-}"; do
    [[ "$octet" =~ ^[0-9]{1,3}$ ]] || return 23
    (( 10#$octet <= 255 )) || return 23
  done
  SCS_INPUT_VALUE="$value"
  return 0
}

scs_input_domain() {
  local value="${1:-}"
  SCS_INPUT_VALUE=""
  value="${value%.}"
  value="$(printf '%s' "$value" | tr '[:upper:]' '[:lower:]')"
  if [[ "$value" =~ ^([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$ ]]; then
    SCS_INPUT_VALUE="$value"
    return 0
  fi
  return 23
}

scs_input_url() {
  local value="${1:-}" host
  SCS_INPUT_VALUE=""
  [[ -z "$value" || "$value" == *[[:space:]]* ]] && return 23
  case "$value" in
    http://*|https://*) ;;
    *) return 23 ;;
  esac
  host="${value#*://}"
  host="${host%%/*}"
  # Sin credenciales incrustadas usuario:clave@host.
  [[ "$host" == *@* ]] && return 23
  host="${host%%:*}"
  if [[ "$host" == "localhost" ]] || scs_input_ip "$host" \
     || scs_input_domain "$host"; then
    SCS_INPUT_VALUE="$value"
    return 0
  fi
  SCS_INPUT_VALUE=""
  return 23
}

scs_input_port() {
  local value="${1:-}"
  SCS_INPUT_VALUE=""
  [[ "$value" =~ ^[0-9]{1,5}$ ]] || return 23
  (( 10#$value >= 1 && 10#$value <= 65535 )) || return 23
  SCS_INPUT_VALUE="$((10#$value))"
  return 0
}

scs_input_text() {
  # scs_input_text <texto> [min] [max]
  local value="${1:-}" min="${2:-1}" max="${3:-2000}"
  SCS_INPUT_VALUE=""
  # Recorta espacios de los extremos.
  value="${value#"${value%%[![:space:]]*}"}"
  value="${value%"${value##*[![:space:]]}"}"
  (( ${#value} >= min && ${#value} <= max )) || return 23
  SCS_INPUT_VALUE="$value"
  return 0
}

# --- Temporales y cancelación -------------------------------------------------------
scs_tmpdir() {
  # Crea (una vez) un temporal propio y deja la ruta en SCS_TMPDIR.
  if [[ -z "$SCS_TMPDIR" ]]; then
    SCS_TMPDIR="$(mktemp -d "${TMPDIR:-/tmp}/scs-${SCS_ACTION_ID}-XXXXXX")" \
      || return 1
  fi
  printf '%s\n' "$SCS_TMPDIR"
  return 0
}

scs_cleanup() {
  if [[ -n "$SCS_TMPDIR" && -d "$SCS_TMPDIR" ]]; then
    rm -rf -- "$SCS_TMPDIR"
  fi
  SCS_TMPDIR=""
}

scs_install_traps() {
  # Opcional: limpieza al salir y cierre cancelled ante INT/TERM.
  # Llamarla después de instalar trampas propias (las sustituye).
  trap 'scs_cleanup' EXIT
  trap 'scs_finish cancelled scs.cancelled "Ejecución cancelada por el operador"; exit 25' INT TERM
}

# --- Cierre estructurado ---------------------------------------------------------------
_scs_status_exit() {
  case "${1:-}" in
    ok) printf '0' ;;
    error) printf '1' ;;
    finding) printf '10' ;;
    not_validated) printf '20' ;;
    not_installed) printf '21' ;;
    permission_denied) printf '22' ;;
    invalid_input) printf '23' ;;
    timeout) printf '24' ;;
    cancelled) printf '25' ;;
    *) printf '' ;;
  esac
}

_scs_status_fin() {
  case "${1:-}" in
    ok) printf 'FIN: OK' ;;
    finding) printf 'FIN: ATENCIÓN' ;;
    not_validated) printf 'FIN: NO VALIDADO' ;;
    not_installed) printf 'FIN: NO INSTALADO' ;;
    permission_denied) printf 'FIN: SIN PERMISO' ;;
    invalid_input) printf 'FIN: ENTRADA INVÁLIDA' ;;
    timeout) printf 'FIN: TIMEOUT' ;;
    cancelled) printf 'FIN: CANCELADO' ;;
    *) printf 'FIN: ERROR' ;;
  esac
}

# [BOOT-DOCTOR-SOMBRA-V2] Emisión del resultado: archivo interno, no terminal.
_scs_result_file_default() {
  local dir=""
  if [[ -n "${SCS_RESULT_DIR:-}" ]]; then
    dir="$SCS_RESULT_DIR"
  elif [[ -n "${SCS_ROOT:-}" ]]; then
    dir="$SCS_ROOT/logs/resultados"
  else
    dir="${XDG_STATE_HOME:-$HOME/.local/state}/scs/resultados"
  fi
  printf '%s/%s.json' "$dir" "$SCS_ACTION_ID"
}

_scs_write_result_file() {
  # _scs_write_result_file <ruta> <json>: atómico, 600, sin stdout.
  local ruta="$1" dir tmp existia=1
  dir="$(dirname -- "$ruta")"
  [[ -d "$dir" ]] || existia=0
  mkdir -p -- "$dir" 2>/dev/null || return 1
  if [[ "$existia" -eq 0 ]]; then
    chmod 700 "$dir" 2>/dev/null || true
  fi
  tmp="$ruta.tmp.$$"
  ( umask 077; printf '%s\n' "$2" > "$tmp" ) 2>/dev/null || return 1
  chmod 600 "$tmp" 2>/dev/null || true
  mv -f -- "$tmp" "$ruta" 2>/dev/null || { rm -f -- "$tmp"; return 1; }
}

scs_finish() {
  # scs_finish <estado> <codigo> <resumen> [siguiente_paso] [severidad]
  # Imprime el FIN legible y emite el resultado scs.result/1 a
  # archivo interno (SCS_RESULT_FILE o logs/resultados/). La línea
  # SCS_RESULT_JSON= solo sale fuera de SCS con SCS_RESULT_JSON=1,
  # para validación manual. Sin identidad declarada no hay JSON.
  # Devuelve el código de salida del estado.
  local status="${1:-error}" code="${2:-scs.error}" summary="${3:-}"
  local next_step="${4:-}" severity="${5:-info}"
  local exit_code
  exit_code="$(_scs_status_exit "$status")"
  if [[ -z "$exit_code" ]]; then
    scs_error "Estado no válido: $status"
    status="error"; code="scs.error"; exit_code=1
  fi
  if [[ ! "$code" =~ ^[a-z][a-z0-9_.-]{1,95}$ ]]; then
    code="scs.error"
  fi
  case "$severity" in
    info|low|medium|high|critical) ;;
    *) severity="info" ;;
  esac

  local fin
  fin="$(_scs_status_fin "$status")"
  if [[ "$status" == "error" ]]; then
    printf '%s\n' "$fin" >&2
  elif [[ "$status" == "ok" ]]; then
    _scs_paint "$SCS_IA" "$fin"
  else
    printf '%s\n' "$fin"
  fi

  local duration_ms=0 now="${EPOCHSECONDS:-0}"
  if (( SCS_START_EPOCH > 0 && now >= SCS_START_EPOCH )); then
    duration_ms=$(( (now - SCS_START_EPOCH) * 1000 ))
  fi
  local timestamp
  timestamp="$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || printf '')"

  local json
  json="{\"schema\":\"$SCS_RESULT_SCHEMA\",\"lib_version\":\"$SCS_LIB_VERSION\""
  json+=",\"ia\":\"$SCS_IA\",\"action_id\":\"$(_scs_json_escape "$SCS_ACTION_ID")\""
  json+=",\"status\":\"$status\",\"code\":\"$(_scs_json_escape "$code")\""
  json+=",\"severity\":\"$severity\""
  json+=",\"summary\":\"$(_scs_json_escape "$(_scs_clip "$summary" 240)")\""
  json+=",\"evidence\":[$SCS_EVIDENCE_JSON]"
  json+=",\"next_step\":\"$(_scs_json_escape "$(_scs_clip "$next_step" 240)")\""
  json+=",\"exit_code\":$exit_code,\"duration_ms\":$duration_ms"
  json+=",\"timestamp\":\"$timestamp\"}"

  # [BOOT-DOCTOR-SOMBRA-V2] Sin identidad declarada no hay JSON:
  # un cierre heredado sin scs_init deja solo su FIN legible, nunca
  # un general/sin_declarar. Dentro de SCS el resultado va a archivo
  # interno; la línea SCS_RESULT_JSON= queda solo para validación
  # manual fuera de la app.
  if [[ "${SCS_IDENTITY_DECLARED:-0}" == "1" ]]; then
    if [[ -n "${SCS_RESULT_FILE:-}" ]]; then
      _scs_write_result_file "$SCS_RESULT_FILE" "$json" || true
    elif [[ "${SCS_APP:-0}" == "1" ]]; then
      _scs_write_result_file "$(_scs_result_file_default)" "$json" || true
    elif [[ "${SCS_RESULT_JSON:-0}" == "1" ]]; then
      printf 'SCS_RESULT_JSON=%s\n' "$json"
    fi
  fi
  scs_cleanup
  return "$exit_code"
}

# Cierres cortos compatibles con el uso anterior.
scs_fin_ok()       { scs_finish ok scs.ok "${1:-Sin hallazgos}"; }
scs_fin_atencion() { scs_finish finding scs.atencion "${1:-Atención requerida}"; }
scs_fin_error()    { scs_finish error scs.error "${1:-Error de ejecución}"; }

# --- Utilidades de terminal (fuera del contrato; sin tty no animan) ------------------
spinner() {
  local pid="${1:-$!}"
  [[ -z "$pid" ]] && return 0
  if [[ ! -t 1 || "${SCS_APP:-0}" == "1" ]]; then
    wait "$pid" 2>/dev/null
    return $?
  fi
  local chars=('⠋' '⠙' '⠹' '⠸' '⠼' '⠴' '⠦' '⠧' '⠇' '⠏')
  local i=0
  while kill -0 "$pid" 2>/dev/null; do
    printf '\r%s Procesando...' "${chars[i]}"
    i=$(( (i + 1) % ${#chars[@]} ))
    sleep 0.1
  done
  printf '\r\033[K'
  wait "$pid" 2>/dev/null
  return $?
}

typewriter() {
  local text="${1:-}"
  if [[ ! -t 1 || "${SCS_APP:-0}" == "1" ]]; then
    printf '%s\n' "$text"
    return 0
  fi
  local i
  for (( i=0; i<${#text}; i++ )); do
    printf '%s' "${text:i:1}"
    sleep 0.03
  done
  printf '\n'
}

draw_box() {
  local text="${1:-}" border="" i
  for (( i=0; i<${#text}+2; i++ )); do border+="═"; done
  printf '╔%s╗\n║ %s ║\n╚%s╝\n' "$border" "$text" "$border"
}

# --- Alias de compatibilidad (migración; no usar en scripts nuevos) ------------------
bsl_ok()        { scs_ok "${1:-}"; }
bsl_warn()      { scs_warn "${1:-}"; }
bsl_error()     { scs_error "${1:-}"; }
bsl_header()    { scs_header "${1:-}" "${2:-}"; }
bsl_fin_ok()    { scs_fin_ok "${1:-}"; }
bsl_fin_error() { scs_fin_error "${1:-}"; }
log_info()  { scs_info "${1:-}"; }
log_ok()    { scs_ok "${1:-}"; }
log_warn()  { scs_warn "${1:-}"; }
log_error() { scs_error "${1:-}"; }
scs_msg_info() { scs_info "${1:-}"; }
scs_msg_ok()   { scs_ok "${1:-}"; }
scs_msg_warn() { scs_warn "${1:-}"; }
scs_msg_err()  { scs_error "${1:-}"; }
primenodex_log() { printf '[PNX] %s\n' "${1:-}"; }
xentinelx_log()  { printf '[XNX] %s\n' "${1:-}"; }
xentelnx_log()   { xentinelx_log "${1:-}"; }
cypherx_log()    { printf '[CPX] %s\n' "${1:-}"; }
system_log()     { printf '[SYS] %s\n' "${1:-}"; }
error_log()      { scs_error "${1:-}"; }
msg()            { printf '[%s] %s\n' "${1:-SYS}" "${4:-}"; }

# Colores y configuración heredados: se conservan solo para no romper
# scripts en migración. En código nuevo usar scs_init/scs_* y declarar la
# configuración en el manifiesto o en el script dueño, no en la librería.
RED="$(_scs_color_code red)";     GREEN="$(_scs_color_code green)"
MAGENTA="$(_scs_color_code magenta)"; YELLOW="$(_scs_color_code yellow)"
CYAN="$(_scs_color_code cyan)";   NC=$'\033[0m'
[[ -z "$RED" ]] && NC=""
BLUE="$CYAN"; WHITE=""; ORANGE="$YELLOW"; MORA="$MAGENTA"; MORA2="$MAGENTA"
PNX="$GREEN"; XNX="$MAGENTA"; CPX="$RED"
BLACKLIST="${BLACKLIST:-/etc/cipherx_blacklist.txt}"
ALLOWLIST="${ALLOWLIST:-/etc/cipherx_allowlist.txt}"
LOGFILE="${LOGFILE:-$HOME/.psx_history.log}"
TOR_PORT="${TOR_PORT:-9050}"
PRIVOXY_PORT="${PRIVOXY_PORT:-8118}"
DNS_PORT="${DNS_PORT:-53}"

# --- Selftest ---------------------------------------------------------------------------
scs_selftest() {
  local fails=0 total=0
  _check() {
    total=$(( total + 1 ))
    if [[ "$2" == "0" ]]; then
      printf '[OK] %s\n' "$1"
    else
      printf '[!!] %s\n' "$1"
      fails=$(( fails + 1 ))
    fi
  }

  [[ "$(_scs_status_exit finding)" == "10" ]]; _check "tabla de estados" $?
  [[ "$(scs_redact 'desde 203.0.113.7 ok')" == "desde [IP] ok" ]]
  _check "redacta IPv4 pública" $?
  [[ "$(scs_redact '127.0.0.1:9050')" == "127.0.0.1:9050" ]]
  _check "conserva loopback" $?
  [[ "$(scs_redact 'aa:bb:cc:dd:ee:ff')" == "[MAC]" ]]
  _check "redacta MAC" $?
  [[ "$(scs_redact "$HOME/.env")" == "~/.env" ]]
  _check "redacta home" $?
  [[ "$(scs_redact 'token=abc123')" != *"abc123"* ]]
  _check "redacta token" $?
  [[ "$(_scs_json_escape 'a"b\c')" == 'a\"b\\c' ]]
  _check "escape JSON comillas y barra" $?
  scs_input_ip "192.168.1.1"; _check "ip válida" $?
  scs_input_ip "999.1.1.1"; [[ $? -eq 23 ]]; _check "ip inválida" $?
  scs_input_url "https://example.com/x"; _check "url válida" $?
  scs_input_url "https://u:p@example.com"; [[ $? -eq 23 ]]
  _check "url con credenciales rechazada" $?
  scs_input_domain "bigshadowlabs.pages.dev"; _check "dominio válido" $?
  scs_input_port "70000"; [[ $? -eq 23 ]]; _check "puerto inválido" $?
  scs_require_cmd bash; _check "dependencia presente por ruta real" $?
  scs_require_cmd scs-no-existe-xyz; [[ $? -eq 21 ]]
  _check "dependencia ausente" $?

  local out
  out="$(
    scs_init pnx pnx_selftest >/dev/null
    scs_evidence selftest.finding low "Hallazgo" "IP 203.0.113.9 token=secreto"
    SCS_RESULT_JSON=1 scs_finish finding selftest.atencion \
      "Revisión necesaria" "Confirmar el paso" low
  )"
  [[ "$out" == *"SCS_RESULT_JSON="*'"schema":"scs.result/1"'* ]]
  _check "resultado scs.result/1" $?
  [[ "$out" != *"203.0.113.9"* && "$out" != *"secreto"* ]]
  _check "evidencia redactada" $?
  [[ "$out" == *"FIN: ATENCIÓN"* ]]
  _check "FIN espejo legible" $?

  if (( fails > 0 )); then
    printf 'FIN: ERROR selftest scs_lib.sh (%d fallos)\n' "$fails"
    return 1
  fi
  printf 'FIN: OK selftest scs_lib.sh v%s (%d comprobaciones)\n' \
    "$SCS_LIB_VERSION" "$total"
  return 0
}

# --- Ejecución directa ---------------------------------------------------------------------
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  case "${1:-}" in
    --selftest|selftest) scs_selftest; exit $? ;;
    --version) printf 'scs_lib.sh %s (%s)\n' "$SCS_LIB_VERSION" "$SCS_RESULT_SCHEMA"; exit 0 ;;
    *)
      printf 'scs_lib.sh es una librería, no un script.\n' >&2
      printf 'Uso: source %s\n' "$0" >&2
      printf 'Prueba: bash %s --selftest\n' "$0" >&2
      exit 23
      ;;
  esac
fi
