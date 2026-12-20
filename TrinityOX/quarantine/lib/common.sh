#!/bin/bash
# ============================================================
# BIGSHADOW LABS | Shadow Core Security
# ------------------------------------------------------------
# Module:  CypherX Shield
# Version: 0.1.0 Alpha "Genesis"
# ------------------------------------------------------------
# @Author:     CypherWolf
# @File:       common.sh
# @Description: Funciones generales (logs, colores, validación)
# ============================================================

# --- CONFIGURACIÓN ---

# --- CONFIGURACIÓN DE RUTAS ---
readonly BLACKLIST="/etc/cipherx_blacklist.txt"
readonly ALLOWLIST="/etc/cipherx_allowlist.txt"
SCS_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)"
readonly LOGFILE="$SCS_ROOT/logs/scs_audit.log"
readonly TOR_PORT=9050
readonly PRIVOXY_PORT=8118
readonly DNS_PORT=53


log_message() {
    local nivel=$1
    local mensaje=$2
    # AQUÍ USAMOS LA VARIABLE: esto es mucho más limpio y seguro
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] [$nivel] - $mensaje" >> "$LOGFILE"
}

# Captura el hostname y user
log_header() {
    echo "--- Sesión: $(date) | Host: $(hostname) | Usuario: $(whoami) ---" >> "$LOGFILE"
}

# --- COLORES BASE (Paleta profesional) ---
readonly RED='\e[38;5;196m'
readonly GREEN='\e[38;5;46m'
readonly CYAN='\e[38;5;51m'
readonly BLUE='\e[38;5;39m'
readonly MAGENTA='\e[38;5;201m'
readonly YELLOW='\e[38;5;226m'
readonly WHITE='\e[38;5;231m'
readonly NC='\e[0m' # No Color (Reset)

# msg "Tipo" "Color" "Icono" "Mensaje"
msg() {
    echo -e "${2}${3} [${1}] ${4}${NC}"
}

# Aliases de identidad (Mantén tu marca)
cypherx_log()   { msg "CypherX" "$RED" "💀" "$1"; }
primenodex_log(){ msg "PrimeNodeX" "$GREEN" "🛡️" "$1"; }
xentelnx_log()  { msg "XentinelX" "$MAGENTA" "👁️" "$1"; }

# Niveles definidos
info_log()    {  msg "INFO" "$BLUE" "ℹ️" "$1"; }
success_log() {  msg "OK" "$CYAN" "✅" "$1"; }
warn_log()    {  msg "WARN" "$YELLOW" "⚠️" "$1"; }
error_log()   {  msg "ERR" "$RED" "❌" "$1"; }

# --- UTILIDADES ---

# Función para verificar si una herramienta está instalada
check_tool() {
    if ! command -v "$1" &> /dev/null; then
        error_log "Herramienta '$1' no encontrada. Instalala antes de continuar."
        exit 1
    fi
}

# Spinner para procesos en background
function spinner(){
  local pid=$!
  local chars=( '⠋' '⠙' '⠹' '⠸' '⠼' '⠴' '⠦' '⠧' '⠇' '⠏' )
  while kill -0 $pid 2>/dev/null; do
    for c in "${chars[@]}"; do
      echo -ne "\r${YELLOW}$c${NC} Procesando..."
      sleep 0.1
    done
  done
  echo -ne "\r"
}

# Efecto maquina de escribir
function typewriter(){
  local text="$1"
  for ((i=0; i<${#text}; i++)); do
    printf "%s" "${text:$i:1}"
    sleep 0.03
  done
  echo ""
}

# --- Box Characters ---
readonly TOP_LEFT="╔"; readonly TOP_RIGHT="╗";
readonly BOT_LEFT="╚"; readonly BOT_RIGHT="╝";
readonly H="═"; readonly V="║";

function draw_box() {
    local text="$1"
    local len=${#text}
    echo -e "${BLUE}${TOP_LEFT}$(printf '%*s' $((len+2)) '' | tr ' ' "$H")${TOP_RIGHT}"
    echo -e "${V} ${text} ${V}"
    echo -e "${BOT_LEFT}$(printf '%*s' $((len+2)) '' | tr ' ' "$H")${BOT_RIGHT}${NC}"
}

# --- GESTIÓN DE CIERRE ---
# Esto evita que el sistema deje procesos colgados si presionas Ctrl+C
trap 'echo -e "\n${RED}Interrupción detectada. Cerrando procesos...${NC}"; exit 1' SIGINT SIGTERM
