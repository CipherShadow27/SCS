#!/usr/bin/env bash
# ============================================================
#  Archivo:     scs_xnx_check_ram.sh  [NEURAL-NET-SOMBRA-V1]
#  Descripción: XentinelX mide memoria RAM. Solo lectura.
#  Ruta:        TrinityOX/xnx/neural_net/scs_xnx_check_ram.sh
#  Contrato:    scs_lib 2.0.1 · scs.result/1 · xnx.check_ram
#  Entrada:     ninguna. Root: no. Red: no.
#  Sombra:      evidencia a logs/resultados/xnx.check_ram.json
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
export SCS_IA="xnx" SCS_ACTION_ID="xnx.check_ram"
if [[ "${SCS_APP:-0}" == "1" && -z "${SCS_RESULT_FILE:-}" ]]; then
  export SCS_RESULT_FILE="$SCS_ROOT/logs/resultados/xnx.check_ram.json"
fi
# shellcheck disable=SC1090
source "$SCS_LIB"
scs_init xnx xnx.check_ram "NEURAL-NET · RAM" || exit $?
scs_install_traps
scs_header
if [[ $# -ne 0 ]]; then
  scs_finish invalid_input entrada.no_declarada \
    "Esta revisión no recibe datos de entrada" "Ejecutarla sin argumentos"
  exit $?
fi
scs_info "XentinelX desliza los dedos por tu memoria RAM..."
if ! scs_require_cmd free; then
  codigo=$?
  scs_evidence xnx.ram.dependencia medium "free no disponible" "codigo=$codigo"
  scs_finish not_installed xnx.check_ram.no_instalado \
    "No pude validar la RAM: falta free" "Instalar procps y reintentar" medium
  exit $?
fi
FREE="$SCS_CMD_PATH"
read -r total usado <<<"$(LC_ALL=C "$FREE" -m 2>/dev/null | awk '/^Mem:/ {print $2, $3; exit}')"
if [[ ! "${total:-}" =~ ^[0-9]+$ || ! "${usado:-}" =~ ^[0-9]+$ || "$total" -eq 0 ]]; then
  scs_evidence xnx.ram.sin_lectura medium "Sin lectura válida de RAM"
  scs_finish not_validated xnx.check_ram.no_validado \
    "No pude validar la memoria RAM" "Reintentar NEURAL-NET" medium
  exit $?
fi
porcentaje="$(awk -v u="$usado" -v t="$total" 'BEGIN {printf "%.2f", (u/t)*100}')"
scs_info "Memoria activa: $usado MB / $total MB (${porcentaje}%)"
scs_evidence xnx.ram.uso info "Uso de RAM medido" \
  "usado_mb=$usado total_mb=$total porcentaje=$porcentaje umbral=80"
if awk -v p="$porcentaje" 'BEGIN {exit !(p > 80)}'; then
  scs_warn "RAM en ${porcentaje}%, arriba del 80%. Estás al límite, lobo."
  scs_finish finding xnx.check_ram.alta \
    "RAM arriba del umbral" "Revisar procesos con mayor memoria" medium
  exit $?
fi
scs_ok "RAM en ${porcentaje}%, dentro de lo normal. Espacio suficiente para mis juegos mentales."
scs_finish ok xnx.check_ram.ok "RAM dentro de lo normal" "" info
exit $?
