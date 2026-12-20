#!/usr/bin/env bash
# ============================================================
#  Archivo:     scs_xnx_check_ram.sh
#  Descripción: parte modular de XentinelX para monitorear la RAM
#  Autor:       CypherWolf
#  BigShadow Labs — proyecto SCS
#  Ruta:        SCS/TrinityOX/xnx/scs_xnx_check_ram.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#  Salida: 0 ok, 1 error, 3 falta la librería.
# ============================================================

SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../.." && pwd)"
SCS_LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ ! -r "$SCS_LIB" ]]; then
  echo "[!!] No se encontró la librería: $SCS_LIB" >&2
  echo "FIN: ERROR falta scs_lib.sh" >&2
  exit 3
fi
# shellcheck disable=SC1091
source "$SCS_LIB"

check_ram_xentinelx() {
  scs_header "XentinelX" "scs_xnx_check_ram.sh"
  echo -e "$MORA2        ╔═══════════════════════════════════════════════════╗$NC"
  echo -e "$MORA2        ║                  🧠 XentinelX–Explorando tus recuerdos activos 🧠                  ║$NC"
  echo -e "$MORA2        ╚═══════════════════════════════════════════════════╝$NC"

  echo -e "\n       $XNX Deslizando los dedos por tu memoria RAM...$NC"

  local mem_info total used percent
  mem_info=$(free -m | grep Mem)
  total=$(echo "$mem_info" | awk '{print $2}')
  used=$(echo "$mem_info" | awk '{print $3}')

  if [[ -z "$total" || "$total" -eq 0 ]]; then
    scs_error "No pude leer la memoria RAM."
    scs_fin_error "sin lectura de free"
    return 1
  fi
  percent=$(awk -v u="$used" -v t="$total" 'BEGIN {printf "%.2f", (u/t)*100}')

  echo -e "\n $MAGENTA       📊 Memoria activa: $YELLOW $used MB / $total MB  ($percent%)$NC"

  if awk -v p="$percent" 'BEGIN { exit !(p > 80) }'; then
    echo -e "\n       $XNX $RED 🫦 Wow... estás al límite. Alguien ha estado guardando demasiados secretos.🔥$NC"
    scs_warn "RAM en ${percent}%, arriba del 80%."
  else
    echo -e "\n       $YELLOW 💜 Mmm...espacio suficiente para mis juegos mentales. Sigue así, lobo.🧠$NC"
    scs_ok "RAM en ${percent}%, dentro de lo normal."
  fi

  scs_fin_ok
  return 0
}

check_ram_xentinelx
exit $?
