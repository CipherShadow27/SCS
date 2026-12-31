#!/usr/bin/env bash
# ============================================================
#  Archivo:     scs_xnx_check_exposure.sh  [INTRUSIONES-SOMBRA-V1]
#  Descripción: XentinelX revisa huella externa y ruta Tor.
#  Ruta:        TrinityOX/xnx/neural_net/scs_xnx_check_exposure.sh
#  Contrato:    scs_lib 2.0.1 · scs.result/1 · xnx.check_exposure
#  Entrada:     ninguna. Root: no.
#  Red:         consulta externa declarada a ipify/icanhazip/
#               ifconfig.me solo para comparar salida directa/Tor.
#  Privacidad:  IP pública y DNS nunca a terminal ni evidencia.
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
export SCS_IA="xnx" SCS_ACTION_ID="xnx.check_exposure"
if [[ "${SCS_APP:-0}" == "1" && -z "${SCS_RESULT_FILE:-}" ]]; then
  export SCS_RESULT_FILE="$SCS_ROOT/logs/resultados/xnx.check_exposure.json"
fi
# shellcheck disable=SC1090
source "$SCS_LIB"
scs_init xnx xnx.check_exposure "Intrusiones · Exposición" || exit $?
scs_install_traps
scs_header
if [[ $# -ne 0 ]]; then
  scs_finish invalid_input entrada.no_declarada \
    "Esta revisión no recibe datos de entrada" "Ejecutarla sin argumentos"
  exit $?
fi
scs_info "XentinelX vigila tu huella externa sin exponerla en pantalla."
if ! scs_require_cmd curl; then
  scs_evidence xnx.exposure.curl medium "curl no disponible"
  scs_finish not_installed xnx.check_exposure.no_instalado \
    "No pude validar exposición: falta curl" "Instalar curl y reintentar" medium
  exit $?
fi
CURL="$SCS_CMD_PATH"
obtener_salida() {
  local ip url
  for url in "https://api.ipify.org" "https://icanhazip.com" "https://ifconfig.me/ip"; do
    ip="$("$CURL" -fsSL "$@" --connect-timeout 5 --max-time 8 "$url" 2>/dev/null | tr -d '[:space:]')"
    if [[ "$ip" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ || "$ip" =~ ^[0-9a-fA-F:]+:[0-9a-fA-F:]+$ ]]; then
      printf '%s' "$ip"; return 0
    fi
  done
  return 1
}
directa="$(obtener_salida || true)"
if [[ -z "$directa" ]]; then
  scs_no_validado "sin salida externa comprobable"
  scs_evidence xnx.exposure.directa medium "Salida directa no validada"
  scs_finish not_validated xnx.check_exposure.no_validado \
    "Exposición externa no validada" "Revisar conexión y reintentar" medium
  exit $?
fi
scs_ok "Salida externa comprobable; dirección oculta por privacidad."
scs_evidence xnx.exposure.directa info "Salida directa comprobable" "direccion=oculta"

hallazgo=0
if scs_require_cmd ss && "$SCS_CMD_PATH" -tln 2>/dev/null | grep -q ':9050 '; then
  tor="$(obtener_salida --socks5-hostname 127.0.0.1:9050 || true)"
  if [[ -n "$tor" && "$tor" != "$directa" ]]; then
    scs_ok "Túnel Tor operativo; salida distinta y oculta."
    scs_evidence xnx.exposure.tor info "Ruta Tor distinta de la directa" "direccion=oculta"
  else
    hallazgo=1
    scs_warn "Tor escucha en 9050, pero su salida no quedó validada como distinta."
    scs_evidence xnx.exposure.tor medium "Ruta Tor no validada" "puerto=9050"
  fi
else
  scs_info "Servicio Tor inactivo; superficie directa declarada, sin hallazgo por sí solo."
  scs_evidence xnx.exposure.tor info "Tor inactivo" "superficie=directa"
fi

dns_total="$(awk '/^nameserver[[:space:]]/ {n++} END {print n+0}' /etc/resolv.conf 2>/dev/null || printf '0')"
scs_info "Servidores DNS configurados: $dns_total · direcciones ocultas."
scs_evidence xnx.exposure.dns info "DNS contados" "total=$dns_total direcciones=ocultas"
if [[ "$dns_total" -eq 0 ]]; then
  scs_finish not_validated xnx.check_exposure.dns_no_validado \
    "DNS no validado" "Revisar configuración de red" medium
  exit $?
fi
if [[ "$hallazgo" -eq 1 ]]; then
  scs_finish finding xnx.check_exposure.atencion \
    "Ruta Tor requiere revisión" "Validar Tor antes de confiar en el túnel" medium
  exit $?
fi
scs_ok "Huella externa auditada. Nada expuesto en esta terminal, lobo."
scs_finish ok xnx.check_exposure.ok "Huella externa auditada" "" info
exit $?
