#!/usr/bin/env bash
# SALUD-MANADA-PNX-V1 Codename: PACKHYGIENE — audita actualizaciones e higiene digital sin root. Solo lectura.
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
LIB="$SCS_SCRIPT_DIR/../../core/lib/scs_lib.sh"
if [[ ! -r "$LIB" ]]; then
    echo "[!!] No se encontró la librería: $LIB" >&2
    echo "FIN: ERROR" >&2
    exit 3
fi
# shellcheck disable=SC1090
source "$LIB"

MODO_APP="${SCS_APP:-0}"
PLAN=()
ALERTA=0

if [[ "$MODO_APP" == "1" ]]; then
    NC=""; VERDE=""; GREEN=""; ROJO=""; ROJO2=""; RED=""
    AMARILLO=""; YELLOW=""; PNX=""
fi

log_info() { [[ "$MODO_APP" == "1" ]] && echo "[..] $1" || echo -e "      $1"; }
log_ok()   { [[ "$MODO_APP" == "1" ]] && echo "[OK] $1" || scs_ok "$1"; }
log_warn() { ALERTA=1; [[ "$MODO_APP" == "1" ]] && echo "[!!] $1" || scs_warn "$1"; }

if [[ "$MODO_APP" == "1" ]]; then
    echo "=== PrimeNodeX | Higiene Digital y Actualizaciones ==="
else
    scs_header "PrimeNodeX" "scs_pnx_cyber_hygiene.sh"
    echo -e "        ╔══════════════════════════════════════════════════╗"
    echo -e "        ║       PrimeNodeX – Higiene Digital y Parches     ║"
    echo -e "        ╚══════════════════════════════════════════════════╝"
    echo
fi

# 1. Revisar actualizaciones pendientes en APT (modo lectura sin root)
if command -v apt >/dev/null 2>&1; then
    LISTA_APT=$(apt list --upgradable 2>/dev/null | grep -v "^Listing" || true)
    PENDIENTES=$(printf "%s\n" "$LISTA_APT" | grep -c . || true)
    SEGURIDAD=$(printf "%s\n" "$LISTA_APT" | grep -ci "security" || true)

    if [[ "${SEGURIDAD:-0}" -gt 0 ]]; then
        log_warn "Hay $SEGURIDAD actualizaciones de SEGURIDAD pendientes (total: $PENDIENTES paquetes)."
        PLAN+=("Aplicar parches de seguridad de inmediato: sudo apt update && sudo apt upgrade")
    elif [[ "${PENDIENTES:-0}" -gt 15 ]]; then
        log_info "Hay $PENDIENTES actualizaciones generales disponibles."
        PLAN+=("Actualizar paquetes del sistema en un momento libre: sudo apt update && sudo apt upgrade")
    else
        log_ok "Sistema al día ($PENDIENTES paquetes pendientes, 0 críticos de seguridad)."
    fi
fi

# 2. Verificar presencia de bloqueador de rastreadores en perfil de Firefox (si existe)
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

# 3. Verificar gestores de contraseñas locales ligeros (KeePass/KeePassXC)
if command -v keepassxc >/dev/null 2>&1 || command -v keepass >/dev/null 2>&1; then
    log_ok "Gestor de contraseñas cifrado disponible (KeePass/KeePassXC)."
else
    log_info "Sin gestor de contraseñas cifrado instalado (KeePass/KeePassXC)."
    PLAN+=("Considerar KeePass o KeePassXC para guardar contraseñas cifradas localmente sin depender de la nube.")
fi

if [[ "$MODO_APP" != "1" ]]; then
    echo
    echo "      El plan de PrimeNodeX para higiene digital:"
else
    echo "--- PLAN PRIMENODEX ---"
fi

if [[ "${#PLAN[@]}" -eq 0 ]]; then
    log_ok "Higiene digital óptima. Sin acciones pendientes."
else
    i=1
    for paso in "${PLAN[@]}"; do
        if [[ "$MODO_APP" == "1" ]]; then
            echo "PASO $i: $paso"
        else
            echo "      $i. $paso"
        fi
        i=$((i+1))
    done
fi

echo "FIN: OK"
exit $([[ "$ALERTA" -eq 1 ]] && echo 2 || echo 0)
