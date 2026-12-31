#!/usr/bin/env bash
# Archivo: scs_xnx_hygiene_audit.sh [AUDITORIA-SOMBRA-V1]
# Contrato: scs_lib 2.0.1 · scs.result/1 · xnx.hygiene_audit
# Entrada: ninguna. Root/red: no. Solo lectura salvo línea base explícita.
# Privacidad: sin nombres USB, rutas ni archivos en salida/evidencia.
set -u
SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../../.." && pwd)"
SCS_LIB="$SCS_ROOT/core/lib/scs_lib.sh"
[[ -r "$SCS_LIB" ]] || { printf 'FIN: NO INSTALADO\n' >&2; exit 21; }
export SCS_IA="xnx" SCS_ACTION_ID="xnx.hygiene_audit"
[[ "${SCS_APP:-0}" == "1" && -z "${SCS_RESULT_FILE:-}" ]] && export SCS_RESULT_FILE="$SCS_ROOT/logs/resultados/xnx.hygiene_audit.json"
# shellcheck disable=SC1090
source "$SCS_LIB"
scs_init xnx xnx.hygiene_audit "Auditoría · Higiene" || exit $?
scs_install_traps; scs_header
[[ $# -eq 0 ]] || { scs_finish invalid_input entrada.no_declarada "Esta revisión no recibe datos" "Ejecutarla sin argumentos"; exit $?; }
scs_info "XentinelX revisa USB y permisos sensibles, solo conteos."
hallazgo=0; no_validado=0
whitelist="$HOME/.config/scs/known_usb.txt"
if scs_require_cmd lsusb; then
  usb="$("$SCS_CMD_PATH" 2>/dev/null | awk '{$1=$2=$3=$4=$5=""; sub(/^ +/,""); print}' | sort -u)"
  total="$(printf '%s\n' "$usb" | awk 'NF {n++} END {print n+0}')"
  if [[ ! -f "$whitelist" ]]; then
    no_validado=1; scs_no_validado "sin línea base USB; $total dispositivos, nada escrito"
    scs_evidence xnx.hygiene.usb medium "Línea base USB ausente" "total=$total"
    if [[ "${SCS_BASELINE_WRITE:-0}" == "1" && "$total" -gt 0 ]]; then
      mkdir -p "$(dirname "$whitelist")"; (umask 077; printf '%s\n' "$usb" > "$whitelist")
    fi
  else
    nuevos=0
    while IFS= read -r dev; do [[ -n "$dev" ]] && ! grep -Fqx "$dev" "$whitelist" && nuevos=$((nuevos+1)); done <<<"$usb"
    scs_info "USB detectados: $total · nuevos contra línea base: $nuevos"
    scs_evidence xnx.hygiene.usb info "USB comparados" "total=$total nuevos=$nuevos"
    [[ "$nuevos" -gt 0 ]] && { hallazgo=1; scs_warn "Hay USB nuevos contra la línea base."; }
  fi
else
  no_validado=1; scs_no_validado "falta lsusb; USB no validado"
  scs_evidence xnx.hygiene.lsusb medium "lsusb no disponible"
fi
expuestos=0
for dir in "$HOME" "$HOME/Escritorio" "$HOME/Desktop" "$HOME/Descargas" "$HOME/Downloads" "$HOME/Documentos" "$HOME/.ssh"; do
  [[ -d "$dir" ]] || continue
  while IFS= read -r archivo; do
    perms="$(stat -c '%a' "$archivo" 2>/dev/null || printf '600')"
    if [[ "${perms:1:1}" != "0" || "${perms:2:1}" != "0" ]]; then expuestos=$((expuestos+1)); fi
  done < <(find "$dir" -maxdepth 1 -type f \( -name '.env' -o -name 'id_rsa' -o -name 'id_ed25519' -o -name '*.pem' -o -name '*.key' -o -name 'cookies.txt' -o -iname '*password*' -o -iname '*clave*' \) 2>/dev/null)
done
scs_info "Archivos sensibles con permisos abiertos: $expuestos"
scs_evidence xnx.hygiene.secretos info "Permisos sensibles contados" "expuestos=$expuestos"
[[ "$expuestos" -gt 0 ]] && { hallazgo=1; scs_warn "Hay llaves o archivos sensibles expuestos."; }
if [[ "$hallazgo" -eq 1 ]]; then scs_finish finding xnx.hygiene_audit.atencion "Higiene requiere revisión" "Revisar USB o permisos y repetir" medium; exit $?; fi
if [[ "$no_validado" -eq 1 ]]; then scs_finish not_validated xnx.hygiene_audit.no_validado "Higiene no validada por completo" "Completar línea base o lsusb y repetir" medium; exit $?; fi
scs_ok "USB y permisos sensibles en orden."
scs_finish ok xnx.hygiene_audit.ok "Higiene en orden" "" info; exit $?
