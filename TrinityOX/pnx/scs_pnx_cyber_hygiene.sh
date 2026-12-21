#!/usr/bin/env bash
# ============================================================
#  Archivo:     scs_pnx_cyber_hygiene.sh
#  Descripción: PrimeNodeX audita actualizaciones pendientes,
#               privacidad en navegadores y hábitos seguros
#               sin requerir root, entregando siempre un plan.
#  Autor:       CypherWolf / BigShadow Labs
#  Ruta:        TrinityOX/pnx/scs_pnx_cyber_hygiene.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#  Salida: 0 ok, 1 error, 2 mejoras pendientes, 3 falta lib.
# ============================================================

SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../.." && pwd)"
LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ ! -r "$LIB" ]]; then
    echo "[!!] No se encontró la librería: $LIB" >&2
    echo "FIN: ERROR" >&2
    exit 3
fi
# shellcheck disable=SC1090
source "$LIB"

PLAN=()
ALERTA=0

scs_banner "PrimeNodeX" "scs_pnx_cyber_hygiene.sh" "PrimeNodeX – Higiene Digital y Parches"

if command -v apt >/dev/null 2>&1; then
    PENDIENTES=$(apt list --upgradable 2>/dev/null | grep -v "^Listing" | wc -l | tr -d ' ')
    SEGURIDAD=$(apt list --upgradable 2>/dev/null | grep -i "security" | wc -l | tr -d ' ')

    if [[ "${SEGURIDAD:-0}" -gt 0 ]]; then
        log_warn "Hay $SEGURIDAD actualizaciones de SEGURIDAD pendientes (total: $PENDIENTES paquetes)."
        ALERTA=1
        PLAN+=("Aplicar parches de seguridad de inmediato: sudo apt update && sudo apt upgrade")
    elif [[ "${PENDIENTES:-0}" -gt 15 ]]; then
        log_info "Hay $PENDIENTES actualizaciones generales disponibles."
        ALERTA=1
        PLAN+=("Actualizar paquetes del sistema en un momento libre: sudo apt update && sudo apt upgrade")
    else
        log_ok "Sistema al día ($PENDIENTES paquetes pendientes, 0 críticos de seguridad)."
    fi
fi

FF_DIR="$HOME/.mozilla/firefox"
if [[ -d "$FF_DIR" ]]; then
    UBLOCK=$(find "$FF_DIR" -maxdepth 3 -iname "*ublock*" 2>/dev/null | head -n 1 || true)
    if [[ -n "$UBLOCK" ]]; then
        log_ok "Navegador Firefox protegido con extensión bloqueadora de rastreadores/anuncios."
    else
        log_info "Firefox detectado sin extensión uBlock Origin visible en el perfil."
        PLAN+=("Instalar uBlock Origin en Firefox para bloquear rastreadores, malvertising y ahorrar RAM.")
    fi
fi

if command -v keepassxc >/dev/null 2>&1; then
    log_ok "Gestor de contraseñas cifrado disponible (KeePassXC)."
else
    log_info "Sin gestor de contraseñas cifrado instalado (KeePassXC)."
    PLAN+=("Considerar KeePassXC para guardar contraseñas cifradas localmente sin depender de la nube.")
fi

if [[ "${#PLAN[@]}" -eq 0 ]]; then
    log_ok "Higiene digital óptima. Sin acciones pendientes."
else
    i=1
    for paso in "${PLAN[@]}"; do
        echo "PASO $i: $paso"
        i=$((i+1))
    done
fi

[[ "$ALERTA" -eq 1 ]] && scs_fin_atencion || scs_fin_ok
exit $([[ "$ALERTA" -eq 1 ]] && echo 2 || echo 0)
