#!/usr/bin/env bash
# ============================================================
#  Archivo:     scs_xnx_check_intrusions.sh  [NEURAL-NET-SOMBRA-V1]
#  Descripción: XentinelX revisa conexiones, escucha, vecinos,
#               promiscuidad y sniffers. Solo lectura, sin root.
#  Ruta:        TrinityOX/xnx/neural_net/scs_xnx_check_intrusions.sh
#  Contrato:    scs_lib 2.0.1 · scs.result/1 · xnx.check_intrusions
#  Entrada:     ninguna. Red externa: no. Escritura: ninguna
#               salvo línea base si SCS_BASELINE_WRITE=1 explícito.
#  Privacidad:  terminal y evidencia solo conteos; sin IP ni MAC.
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
export SCS_IA="xnx" SCS_ACTION_ID="xnx.check_intrusions"
if [[ "${SCS_APP:-0}" == "1" && -z "${SCS_RESULT_FILE:-}" ]]; then
  export SCS_RESULT_FILE="$SCS_ROOT/logs/resultados/xnx.check_intrusions.json"
fi
# shellcheck disable=SC1090
source "$SCS_LIB"
scs_init xnx xnx.check_intrusions "NEURAL-NET · Intrusiones" || exit $?
scs_install_traps
scs_header
if [[ $# -ne 0 ]]; then
  scs_finish invalid_input entrada.no_declarada \
    "Esta revisión no recibe datos de entrada" "Ejecutarla sin argumentos"
  exit $?
fi
scs_info "XentinelX despliega sensores táctiles. Solo conteos, sin exponer direcciones."
hallazgo=0
no_validado=0
severidad="info"

if scs_require_cmd ss; then
  SS="$SCS_CMD_PATH"
  establecidas="$("$SS" -tun state established 2>/dev/null | awk 'NR>1 {n++} END {print n+0}')"
  escucha="$("$SS" -tuln state listening 2>/dev/null | awk 'NR>1 {n++} END {print n+0}')"
  scs_info "Conexiones establecidas: $establecidas · puertos en escucha: $escucha"
  scs_evidence xnx.intrusions.conexiones info "Conexiones contadas" \
    "establecidas=$establecidas escucha=$escucha"
else
  no_validado=1
  scs_no_validado "falta ss; conexiones no validadas"
  scs_evidence xnx.intrusions.ss medium "ss no disponible"
fi

baseline_dir="${HOME}/.config/scs"
mac_whitelist="${baseline_dir}/known_macs.txt"
if scs_require_cmd ip; then
  IP="$SCS_CMD_PATH"
  vecinos="$("$IP" neigh 2>/dev/null | awk '/lladdr/ {print tolower($5)}' | sort -u)"
  total_vecinos="$(printf '%s\n' "$vecinos" | awk 'NF {n++} END {print n+0}')"
  if [[ ! -f "$mac_whitelist" ]]; then
    no_validado=1
    scs_no_validado "sin línea base de vecinos; $total_vecinos detectados, nada escrito"
    scs_evidence xnx.intrusions.linea_base medium "Línea base de vecinos ausente" \
      "vecinos=$total_vecinos"
    if [[ "${SCS_BASELINE_WRITE:-0}" == "1" && "$total_vecinos" -gt 0 ]]; then
      mkdir -p "$baseline_dir"
      (umask 077; printf '%s\n' "$vecinos" > "$mac_whitelist")
      scs_info "Línea base creada por autorización explícita."
    fi
  else
    nuevos=0
    while IFS= read -r mac; do
      [[ -z "$mac" ]] && continue
      grep -qx "$mac" "$mac_whitelist" || nuevos=$((nuevos + 1))
    done <<<"$vecinos"
    scs_info "Vecinos LAN: $total_vecinos · nuevos contra línea base: $nuevos"
    scs_evidence xnx.intrusions.vecinos info "Vecinos comparados" \
      "total=$total_vecinos nuevos=$nuevos"
    if [[ "$nuevos" -gt 0 ]]; then
      hallazgo=1; severidad="medium"
      scs_warn "Hay dispositivos nuevos en LAN. Revisar antes de confiar."
      if [[ "${SCS_BASELINE_WRITE:-0}" == "1" ]]; then
        while IFS= read -r mac; do
          [[ -n "$mac" ]] && ! grep -qx "$mac" "$mac_whitelist" && printf '%s\n' "$mac" >> "$mac_whitelist"
        done <<<"$vecinos"
      fi
    fi
  fi
  if "$IP" link 2>/dev/null | grep -q PROMISC; then
    hallazgo=1; severidad="high"
    scs_warn "Interfaz en modo promiscuo detectada."
    scs_evidence xnx.intrusions.promiscuo high "Interfaz promiscua detectada"
  else
    scs_ok "Sin interfaces promiscuas evidentes."
    scs_evidence xnx.intrusions.promiscuo info "Sin promiscuidad evidente"
  fi
else
  no_validado=1
  scs_no_validado "falta ip; vecinos y promiscuidad no validados"
  scs_evidence xnx.intrusions.ip medium "ip no disponible"
fi

sniffers="$(ps aux 2>/dev/null | grep -Ei '[w]ireshark|[t]cpdump|[e]ttercap|[d]sniff|[s]nort' | awk 'END {print NR+0}')"
scs_info "Herramientas de sniffing activas: $sniffers"
scs_evidence xnx.intrusions.sniffers info "Sniffers contados" "activos=$sniffers"
if [[ "$sniffers" -gt 0 ]]; then
  hallazgo=1
  [[ "$severidad" == "info" ]] && severidad="medium"
  scs_warn "Hay herramientas de sniffing activas. Confirmar que sean tuyas."
fi

if [[ "$hallazgo" -eq 1 ]]; then
  scs_finish finding xnx.check_intrusions.atencion \
    "XentinelX detectó algo para revisar" \
    "Revisar el detalle en XNX antes de actuar" "$severidad"
  exit $?
fi
if [[ "$no_validado" -eq 1 ]]; then
  scs_finish not_validated xnx.check_intrusions.no_validado \
    "Intrusiones no quedó validado por completo" \
    "Completar dependencias o línea base y reintentar" medium
  exit $?
fi
scs_ok "Sin intrusos evidentes. Todo bajo mis redes neuronales, lobo."
scs_finish ok xnx.check_intrusions.ok "Sin intrusos evidentes" "" info
exit $?
