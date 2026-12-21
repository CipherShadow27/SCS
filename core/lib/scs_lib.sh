#!/usr/bin/env bash
# ============================================================
#  BIGSHADOW LABS — scs_lib.sh
#  Librería general de bash del proyecto SCS, homologada
#  para SCS_App. Todo lo del proyecto lleva prefijo scs_:
#  scs_lib.sh y los scripts scs_<action>.sh /
#  scs_<ia>_<action>.sh en TrinityOX/.
#
#  Uso:  source /ruta/a/scs_lib.sh
#
#  Reglas SCS:
#  - Se puede cargar varias veces sin errores.
#  - Colores solo si hay terminal real (tty). En la terminal
#    embebida de SCS la salida va en texto plano, sin códigos ANSI.
#  - Nada de read, clear, GUI ni notify-send aquí adentro.
#  - Marcadores [OK] / [!!] y FIN: OK / FIN: ERROR.
#  - Códigos de salida: 0 ok, 1 error, 2 uso incorrecto,
#    3 falta una dependencia o un archivo.
# ============================================================

# --- Guardia: cargar una sola vez ---
if [[ -n "${SCS_LIB_LOADED:-}" ]]; then
  return 0 2>/dev/null || exit 0
fi
SCS_LIB_LOADED=1

# --- Colores: solo con tty real ---
if [[ -t 1 && -z "${NO_COLOR:-}" ]]; then
  RED='\e[38;5;196m'
  GREEN='\e[38;5;46m'
  BLUE='\e[38;5;39m'
  MAGENTA='\e[38;5;201m'
  YELLOW='\e[38;5;226m'
  ORANGE='\e[38;5;166m'
  WHITE='\e[38;5;231m'
  CYAN='\e[38;5;51m'
  MORA='\e[38;5;93m'
  MORA2='\e[38;5;135m'
  NC='\e[0m'
else
  RED=''; GREEN=''; BLUE=''; MAGENTA=''; YELLOW=''
  ORANGE=''; WHITE=''; CYAN=''; MORA=''; MORA2=''; NC=''
fi

# --- Colores por IA (los que usan los scripts) ---
PNX="$GREEN"     # PrimeNodeX
XNX="$MAGENTA"   # XentinelX
CPX="$RED"       # CypherX

# --- Configuración de rutas ---
BLACKLIST="/etc/cipherx_blacklist.txt"
ALLOWLIST="/etc/cipherx_allowlist.txt"
LOGFILE="$HOME/.psx_history.log"
TOR_PORT=9050
PRIVOXY_PORT=8118
DNS_PORT=53

# --- Caracteres de caja ---
TOP_LEFT="╔"; TOP_RIGHT="╗"
BOT_LEFT="╚"; BOT_RIGHT="╝"
H="═"; V="║"

# --- Log central ---
# Uso: msg "Tipo" "Color" "Icono" "Mensaje"
msg() {
  echo -e "${2}${3} [${1}] ${4}${NC}"
}

cypherx_log()    { if [[ "${SCS_APP:-0}" == "1" ]]; then echo "[CPX] $1"; else msg "CypherX" "$RED" "[CPX]" "$1"; fi; }
primenodex_log() { if [[ "${SCS_APP:-0}" == "1" ]]; then echo "[PNX] $1"; else msg "PrimeNodeX" "$GREEN" "[PNX]" "$1"; fi; }
xentinelx_log()  { if [[ "${SCS_APP:-0}" == "1" ]]; then echo "[XNX] $1"; else msg "XentinelX" "$MAGENTA" "[XNX]" "$1"; fi; }
# Alias viejo, por compatibilidad con scripts que ya lo usan así
xentelnx_log()   { xentinelx_log "$1"; }
system_log()     { echo "[SYS] $1"; }
error_log()      { echo -e "${RED}[!!] Error: ${1}${NC}"; }

# --- Marcadores SCS ---
scs_ok()    { echo -e "${GREEN}[OK]${NC} $1"; }
scs_warn()  { echo -e "${YELLOW}[!!]${NC} $1"; }
scs_error() { echo -e "${RED}[!!]${NC} $1" >&2; }

# Encabezado común de script
# Uso: scs_header "XentinelX" "check_cpu_xentinelx.sh"
scs_header() {
  echo -e "${MAGENTA}=== BIGSHADOW LABS | ${1} | ${2} ===${NC}"
}

# Cierre común. Uso: scs_fin_ok   /   scs_fin_error "motivo"
scs_fin_ok() {
  echo -e "${GREEN}FIN: OK${NC}"
}
scs_fin_error() {
  echo -e "${RED}FIN: ERROR${NC} ${1:-}" >&2
}

# --- Spinner ---
# Uso: (sleep 3) & spinner
# Sin tty no anima, solo espera a que el proceso termine.
spinner() {
  local pid=$!
  [[ -z "$pid" ]] && return 0
  if [[ ! -t 1 ]]; then
    wait "$pid" 2>/dev/null
    return $?
  fi
  local chars=( '⠋' '⠙' '⠹' '⠸' '⠼' '⠴' '⠦' '⠧' '⠇' '⠏' )
  local i=0
  while kill -0 "$pid" 2>/dev/null; do
    printf "\r${YELLOW}%s${NC} Procesando..." "${chars[i]}"
    i=$(( (i + 1) % ${#chars[@]} ))
    sleep 0.1
  done
  printf "\r\033[K"
  wait "$pid" 2>/dev/null
  return $?
}

# --- Efecto máquina de escribir ---
# Sin tty imprime directo, para no frenar la terminal de SCS.
typewriter() {
  local text="$1"
  if [[ ! -t 1 ]]; then
    echo "$text"
    return 0
  fi
  local i
  for ((i=0; i<${#text}; i++)); do
    printf "%s" "${text:$i:1}"
    sleep 0.03
  done
  echo ""
}

# --- Caja de texto ---
# Uso: draw_box "Hola Mundo"
draw_box() {
  local text="$1"
  local len=${#text}
  local border=""
  local i
  for ((i=0; i<len+2; i++)); do
    border+="$H"
  done
  echo -e "${BLUE}${TOP_LEFT}${border}${TOP_RIGHT}"
  echo -e "${V} ${text} ${V}"
  echo -e "${BOT_LEFT}${border}${BOT_RIGHT}${NC}"
}

# Alias viejos bsl_*, por compatibilidad
bsl_ok()        { scs_ok "$@"; }
bsl_warn()      { scs_warn "$@"; }
bsl_error()     { scs_error "$@"; }
bsl_header()    { scs_header "$@"; }
bsl_fin_ok()    { scs_fin_ok "$@"; }
bsl_fin_error() { scs_fin_error "$@"; }

# Si se ejecuta directo en vez de cargarse, avisa y sale con 2.
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  echo "scs_lib.sh es una librería, no un script." >&2
  echo "Uso: source ${0}" >&2
  exit 2
fi

# ============================================================
#  BLOQUE ESTÁNDAR DE ADAPTACIÓN SCS_APP=1 (Copiar en scs_lib.sh)
# ============================================================

MODO_APP="${SCS_APP:-0}"

# 1. Neutralizar colores ANSI si corre embebido en CustomTkinter
if [[ "$MODO_APP" == "1" ]]; then
    NC=""
    VERDE=""
    GREEN=""
    ROJO=""
    ROJO2=""
    RED=""
    AMARILLO=""
    YELLOW=""
    MORA=""
    MORA2=""
    MAGENTA=""
    AZUL=""
    CIAN=""
    PNX=""
    XNX=""
    CPX=""
fi

# 2. Encabezado dual (Banner visual en terminal vs. Cabecera plana en App)
scs_banner() {
    local agente="$1"
    local script_name="$2"
    local titulo="$3"

    if [[ "$MODO_APP" == "1" ]]; then
        echo "=== $agente | $titulo ($script_name) ==="
    else
        scs_header "$agente" "$script_name"
        echo "        ╔══════════════════════════════════════════════════╗"
        echo "        ║        $titulo          ║"
        echo "        ╚══════════════════════════════════════════════════╝"
        echo
    fi
}

# 3. Funciones de impresión sin emojis en modo App
scs_msg_info() {
    if [[ "$MODO_APP" == "1" ]]; then
        echo "[..] $1"
    else
        echo -e "      $1"
    fi
}

scs_msg_ok() {
    if [[ "$MODO_APP" == "1" ]]; then
        echo "[OK] $1"
    else
        scs_ok "$1"
    fi
}

scs_msg_warn() {
    if [[ "$MODO_APP" == "1" ]]; then
        echo "[!!] $1"
    else
        scs_warn "$1"
    fi
}

scs_msg_err() {
    if [[ "$MODO_APP" == "1" ]]; then
        echo "[ERR] $1" >&2
    else
        scs_error "$1"
    fi
}

# TRINITY-SCRIPTS-V1 salida comun: encabezados, FIN y niveles.
# En SCS_APP=1: texto plano, sin emoji ni ANSI. Fuera: color por IA.
scs_info() { if [[ "${SCS_APP:-0}" == "1" ]]; then echo "[..] $1"; else echo -e "      $1"; fi; }
scs_atencion() { if [[ "${SCS_APP:-0}" == "1" ]]; then echo "[!!] $1"; else scs_warn "$1"; fi; }
scs_no_validado() { echo "[..] NO VALIDADO: $1"; }
scs_fin_atencion() { echo "FIN: ATENCIÓN ${1:-}"; }
log_info() { scs_info "$1"; }
log_ok() { scs_msg_ok "$1"; }
log_warn() { scs_atencion "$1"; }
log_error() { scs_msg_err "$1"; }
