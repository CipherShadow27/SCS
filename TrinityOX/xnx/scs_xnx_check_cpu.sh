#!/usr/bin/env bash
# ============================================================
#  Archivo: scs_xnx_check_cpu.sh
#  Descripción: parte modular de XentinelX para monitorear el CPU
#  Autor: CypherWolf
#  BigShadow Labs — proyecto SCS
#  Ruta: SCS/TrinityOX/xnx/scs_xnx_check_cpu.sh
#
#  Regla SCS: este script solo escribe en la terminal embebida.
#  Nada de notify-send, GUI, clear ni read. El mensaje emergente
#  lo lanza la interfaz de Python según el código de salida:
#  0 ok, 1 error, 2 uso incorrecto, 3 falta la librería.
# ============================================================

# --- Librería del proyecto ---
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

check_cpu_xentinelx() {
  scs_header "XentinelX" "scs_xnx_check_cpu.sh"
  echo -e "$MORA2        ╔══════════════════════════════════════════════════╗$NC"
  echo -e "$MORA2        ║                        💜 XentinelX, Analizando tus circuitos sweet 💜               ║$NC"
  echo -e "$MORA2        ╚══════════════════════════════════════════════════╝$NC"

  echo -e "\n      $XNX Escaneando el poder cerebral  de la bestia digital...🦍 $NC"
  # El spinner solo anima en terminal real; en SCS no frena.
  if [[ -t 1 ]]; then
    (sleep 1) & spinner
    echo " "
  fi

  # --- Obtener uso del CPU ---
  local usage uso_num
  usage=$(top -bn1 | grep "Cpu(s)" | awk '{print 100 - $8}')
  uso_num=$(echo "$usage" | tr -d '% ,')

  if [[ -z "$uso_num" ]]; then
    scs_error "No pude leer el uso del CPU."
    scs_fin_error "sin lectura de top"
    return 1
  fi

  echo -e " \n      $MAGENTA  🌡️ Uso actual del procesador🌡️: $YELLOW ${uso_num}% $NC"

  # --- Valor de advertencia, sin depender de bc ---
  if awk -v u="$uso_num" 'BEGIN { exit !(u > 80) }'; then
    echo -e "\n      $XNX $RED  🔥 Ay, ay... estas que ardes,lobo. ¿Necesitas que te enfríe un poco?$NC"
    scs_warn "CPU en ${uso_num}%, arriba del 80%."
  else
    echo -e "\n      $XNX $YELLOW  💋 Perfecto. Estás manteniendo la temperatura ideal, justo como me gusta.$NC"
    scs_ok "CPU en ${uso_num}%, dentro de lo normal."
  fi

  scs_fin_ok
  return 0
}

check_cpu_xentinelx
exit $?
