#!/usr/bin/env bash
# Archivo: scs_xnx_dns_leak.sh [AUDITORIA-SOMBRA-V1]
# Contrato: scs_lib 2.0.1 · scs.result/1 · xnx.dns_leak
# Entrada: ninguna. Root/red externa: no. Solo lectura.
# Privacidad: sin DNS, rutas ni nombres sensibles en salida/evidencia.
set -u
SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../../.." && pwd)"
SCS_LIB="$SCS_ROOT/core/lib/scs_lib.sh"
[[ -r "$SCS_LIB" ]] || { printf 'FIN: NO INSTALADO\n' >&2; exit 21; }
export SCS_IA="xnx" SCS_ACTION_ID="xnx.dns_leak"
[[ "${SCS_APP:-0}" == "1" && -z "${SCS_RESULT_FILE:-}" ]] && export SCS_RESULT_FILE="$SCS_ROOT/logs/resultados/xnx.dns_leak.json"
# shellcheck disable=SC1090
source "$SCS_LIB"
scs_init xnx xnx.dns_leak "Auditoría · DNS" || exit $?
scs_install_traps; scs_header
[[ $# -eq 0 ]] || { scs_finish invalid_input entrada.no_declarada "Esta revisión no recibe datos" "Ejecutarla sin argumentos"; exit $?; }
scs_info "XentinelX revisa coherencia DNS y permisos sensibles, solo conteos."
dns_total="$(awk '/^nameserver[[:space:]]/ {n++} END {print n+0}' /etc/resolv.conf 2>/dev/null || printf '0')"
dns_local="$(awk '/^nameserver[[:space:]]+(192\.168\.|10\.|172\.(1[6-9]|2[0-9]|3[0-1])\.)/ {n++} END {print n+0}' /etc/resolv.conf 2>/dev/null || printf '0')"
vpn=0
if scs_require_cmd ip && "$SCS_CMD_PATH" -o link show 2>/dev/null | awk -F': ' '{print $2}' | grep -Eq '^(tun|wg|proton|mullvad)'; then vpn=1; fi
scs_info "DNS configurados: $dns_total · locales: $dns_local · VPN activa: $vpn"
scs_evidence xnx.dns.estado info "Estado DNS contado" "total=$dns_total locales=$dns_local vpn=$vpn"
hallazgo=0; no_validado=0
[[ "$dns_total" -eq 0 ]] && no_validado=1
if [[ "$vpn" -eq 1 && "$dns_local" -gt 0 ]]; then
  hallazgo=1; scs_warn "Posible fuga DNS: VPN activa con DNS local."
  scs_evidence xnx.dns.fuga medium "VPN con DNS local"
fi
expuestos=0
for dir in "$HOME" "$HOME/Escritorio" "$HOME/Desktop" "$HOME/Descargas" "$HOME/Downloads" "$HOME/Documentos"; do
  [[ -d "$dir" ]] || continue
  while IFS= read -r archivo; do
    perms="$(stat -c '%a' "$archivo" 2>/dev/null || printf '600')"
    [[ "${perms: -1}" != "0" ]] && expuestos=$((expuestos+1))
  done < <(find "$dir" -maxdepth 1 -type f \( -name '.env' -o -name 'id_rsa' -o -name '*.pem' -o -iname '*password*' -o -iname '*clave*' \) 2>/dev/null)
done
scs_info "Archivos sensibles legibles por otros: $expuestos"
scs_evidence xnx.dns.secretos info "Permisos sensibles contados" "expuestos=$expuestos"
if [[ "$expuestos" -gt 0 ]]; then hallazgo=1; scs_warn "Hay archivos sensibles con permisos abiertos."; fi
if [[ "$hallazgo" -eq 1 ]]; then scs_finish finding xnx.dns_leak.atencion "Auditoría DNS requiere revisión" "Corregir DNS o permisos y repetir" medium; exit $?; fi
if [[ "$no_validado" -eq 1 ]]; then scs_finish not_validated xnx.dns_leak.no_validado "DNS no validado" "Revisar configuración de red" medium; exit $?; fi
scs_ok "Sin fugas DNS evidentes ni secretos mal protegidos."
scs_finish ok xnx.dns_leak.ok "DNS en orden" "" info; exit $?
