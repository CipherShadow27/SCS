#!/usr/bin/env bash
# ============================================================
#  Archivo:     scs_xnx_check_cpu.sh  [NEURAL-NET-SOMBRA-V1]
#  Descripción: XentinelX mide uso de CPU. Solo lectura.
#  Ruta:        TrinityOX/xnx/neural_net/scs_xnx_check_cpu.sh
#  Contrato:    scs_lib 2.0.1 · scs.result/1 · xnx.check_cpu
#  Entrada:     ninguna. Root: no. Red: no.
#  Sombra:      evidencia a logs/resultados/xnx.check_cpu.json
#               dentro de SCS; nunca JSON en terminal.
# ============================================================
set -u
SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../../.." && pwd)"
SCS_LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ ! -r "$SCS_LIB" ]]; then
  printf '[!!] Falta la librería del contrato scs_lib.sh\n' >&2
  printf 'FIN: NO INSTALADO\n' >&2
  exit 21
fi
export SCS_IA="xnx" SCS_ACTION_ID="xnx.check_cpu"
if [[ "${SCS_APP:-0}" == "1" && -z "${SCS_RESULT_FILE:-}" ]]; then
  export SCS_RESULT_FILE="$SCS_ROOT/logs/resultados/xnx.check_cpu.json"
fi
# shellcheck disable=SC1090
source "$SCS_LIB"
scs_init xnx xnx.check_cpu "NEURAL-NET · CPU" || exit $?
scs_install_traps
scs_header
if [[ $# -ne 0 ]]; then
  scs_finish invalid_input entrada.no_declarada \
    "Esta revisión no recibe datos de entrada" "Ejecutarla sin argumentos"
  exit $?
fi
scs_info "XentinelX escanea el poder cerebral de la bestia digital..."
if ! scs_require_cmd top; then
  codigo=$?
  scs_evidence xnx.cpu.dependencia medium "top no disponible" "codigo=$codigo"
  scs_finish not_installed xnx.check_cpu.no_instalado \
    "No pude validar el CPU: falta top" "Instalar procps y reintentar" medium
  exit $?
fi
TOP="$SCS_CMD_PATH"
uso="$(LC_ALL=C "$TOP" -bn1 2>/dev/null | awk -F'[ ,]+' '/Cpu\(s\)/ {print 100-$8; exit}')"
if [[ ! "$uso" =~ ^[0-9]+([.][0-9]+)?$ ]]; then
  scs_evidence xnx.cpu.sin_lectura medium "Sin lectura válida de CPU"
  scs_finish not_validated xnx.check_cpu.no_validado \
    "No pude validar el uso del CPU" "Reintentar NEURAL-NET" medium
  exit $?
fi
uso="$(awk -v u="$uso" 'BEGIN {printf "%.2f", u}')"
scs_info "Uso actual del procesador: ${uso}%"
scs_evidence xnx.cpu.uso info "Uso de CPU medido" "porcentaje=$uso umbral=80"
if awk -v u="$uso" 'BEGIN {exit !(u > 80)}'; then
  scs_warn "CPU en ${uso}%, arriba del 80%. Ay, ay... estás que ardes, lobo."
  scs_finish finding xnx.check_cpu.alto \
    "CPU arriba del umbral" "Revisar procesos con mayor consumo" medium
  exit $?
fi
scs_ok "CPU en ${uso}%, dentro de lo normal. Temperatura ideal, justo como me gusta."
scs_finish ok xnx.check_cpu.ok "CPU dentro de lo normal" "" info
exit $?
