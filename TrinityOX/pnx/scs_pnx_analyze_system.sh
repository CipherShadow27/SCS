#!/usr/bin/env bash
# Codename: TOASTER (función documentada en docs/scripts_trinityox.md)
# Name: scs_pnx_analyze_system.sh
# Description: PrimeNodeX analiza el sistema y deja un plan. Solo lectura.
# Autor: CypherWolf / BigShadow Labs
# Ruta: TrinityOX/pnx/scs_pnx_analyze_system.sh

SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../.." && pwd)"
LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ ! -f "$LIB" ]]; then
    echo "[!!] No se encontró la librería: $LIB" >&2
    echo "FIN: ERROR"
    exit 3
fi
# shellcheck disable=SC1090
source "$LIB"

MODO="${1:-status}"
PLAN=()
ALERTA=0

scs_banner "PrimeNodeX" "scs_pnx_analyze_system.sh" "PrimeNodeX – Analizando la tostadora"

pct_uso() { df -P "$1" 2>/dev/null | awk 'NR==2 {gsub("%","",$5); print $5}'; }

analizar_discos() {
    log_info "Discos y particiones:"
    df -h -x tmpfs -x devtmpfs -x squashfs 2>/dev/null | \
        awk 'NR==1 || $6 ~ /^\// {printf "      %-28s %6s %6s %6s %5s  %s\n", $1, $2, $3, $4, $5, $6}'
    local p
    for ruta in / /home /tmp /bsl-sctx /bsl-bkp; do
        [[ -d "$ruta" ]] || continue
        p="$(pct_uso "$ruta")"
        [[ "$p" =~ ^[0-9]+$ ]] || continue
        if [[ "$p" -ge 90 ]]; then
            log_warn "$ruta al ${p}%. Esto ya urge."
            ALERTA=1
            PLAN+=("Liberar espacio en $ruta (${p}%): primero auditar, no borrar a ciegas.")
        elif [[ "$p" -ge 80 ]]; then
            log_warn "$ruta al ${p}%. Vigílalo."
            ALERTA=1
            PLAN+=("Revisar qué crece en $ruta (${p}%) esta semana.")
        fi
    done
}

analizar_actualizaciones() {
    log_info "Actualizaciones pendientes:"
    local n
    n="$(apt list --upgradable 2>/dev/null | grep -c upgradable || true)"
    if [[ "$n" =~ ^[0-9]+$ && "$n" -gt 0 ]]; then
        log_warn "$n paquete(s) con actualización disponible."
        ALERTA=1
        PLAN+=("Actualizar con calma: sudo apt update && sudo apt upgrade ($n paquetes).")
    else
        log_ok "Sin actualizaciones pendientes según la caché de apt."
    fi
}

analizar_servicios() {
    log_info "Servicios con error:"
    local fallidos
    fallidos="$(systemctl --failed --no-legend --plain 2>/dev/null | awk '{print $1}')"
    if [[ -n "$fallidos" ]]; then
        echo "$fallidos" | while IFS= read -r srv; do log_warn "Servicio fallido: $srv"; done
        ALERTA=1
        PLAN+=("Revisar servicios fallidos con: systemctl status <servicio>")
    else
        log_ok "Ningún servicio fallido."
    fi
}

estado() {
    log_info "Sistema:   $(uname -srm)"
    log_info "Nodo:      $(hostname)"
    log_info "Encendido: $(uptime -p 2>/dev/null | sed 's/^up //')"
    log_info "CPU:       $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2- | sed 's/^ //') ($(nproc) hilos)"
    local ram_txt ram_pct
    ram_txt="$(free -m | awk 'NR==2 {printf "%s MB / %s MB (%.1f%%)", $3, $2, ($3/$2)*100}')"
    ram_pct="$(free -m | awk 'NR==2 {printf "%d", ($3/$2)*100}')"
    log_info "RAM:       $ram_txt"
    if [[ "$ram_pct" -ge 85 ]]; then
        log_warn "RAM elevada al ${ram_pct}%."
        ALERTA=1
        PLAN+=("RAM al ${ram_pct}%: cierra procesos pesados o revisa con XentinelX.")
    fi

    analizar_discos
    analizar_actualizaciones
    analizar_servicios

    if [[ "${#PLAN[@]}" -eq 0 ]]; then
        log_ok "La tostadora está sana. No toques nada, sigue trabajando."
    else
        local i=1
        for paso in "${PLAN[@]}"; do
            echo "PASO $i: $paso"
            i=$((i+1))
        done
    fi
    [[ "$ALERTA" -eq 1 ]] && scs_fin_atencion || scs_fin_ok
    exit 0
}

case "$MODO" in
    status|estado)           estado ;;
    disks|discos)            analizar_discos; scs_fin_ok ;;
    updates|actualizaciones) analizar_actualizaciones; scs_fin_ok ;;
    services|servicios)      analizar_servicios; scs_fin_ok ;;
    *)
        log_warn "Modo no permitido: $MODO (usa: status, disks, updates, services)"
        scs_fin_error "modo invalido"
        exit 2
        ;;
esac
