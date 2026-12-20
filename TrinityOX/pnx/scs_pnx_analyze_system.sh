#!/usr/bin/env bash
# Codename: TOASTER (función documentada en docs/scripts_trinityox.md)
# Name: scs_pnx_analyze_system.sh
# Description: PrimeNodeX analiza el sistema y deja un plan. Solo lectura.
# Autor: CypherWolf / BigShadow Labs
# Ruta: TrinityOX/pnx/scs_pnx_analyze_system.sh
#
# PNX no vigila como XentinelX ni defiende como CypherX:
# PNX es lógica, arquitectura y contacto con el usuario.
# Su trabajo es mirar la máquina completa, explicar qué pasa
# en palabras claras y dejar un plan. Nunca deja al usuario
# sin plan.
#
# Uso:
#   scs_pnx_analyze_system.sh                análisis completo
#   scs_pnx_analyze_system.sh discos         solo discos
#   scs_pnx_analyze_system.sh actualizaciones
#   scs_pnx_analyze_system.sh servicios
# Todo es lectura: sin root, sin borrar, sin actualizar nada.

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

scs_header "PrimeNodeX" "scs_pnx_analyze_system.sh"
echo -e "        ╔══════════════════════════════════════════════════╗"
echo -e "        ║                               PrimeNodeX – Analizando la tostadora.             ║"
echo -e "        ╚══════════════════════════════════════════════════╝"
echo

pct_uso() { df -P "$1" 2>/dev/null | awk 'NR==2 {gsub("%","",$5); print $5}'; }

analizar_discos() {
    echo "      Discos y particiones:"
    df -h -x tmpfs -x devtmpfs -x squashfs 2>/dev/null | \
        awk 'NR==1 || $6 ~ /^\// {printf "      %-28s %6s %6s %6s %5s  %s\n", $1, $2, $3, $4, $5, $6}'
    local p
    for ruta in / /home /tmp /bsl-sctx /bsl-bkp; do
        [[ -d "$ruta" ]] || continue
        p="$(pct_uso "$ruta")"
        [[ "$p" =~ ^[0-9]+$ ]] || continue
        if [[ "$p" -ge 90 ]]; then
            scs_warn "$ruta al ${p}%. Esto ya urge."
            PLAN+=("Liberar espacio en $ruta (${p}%): primero auditar, no borrar a ciegas.")
        elif [[ "$p" -ge 80 ]]; then
            scs_warn "$ruta al ${p}%. Vigílalo."
            PLAN+=("Revisar qué crece en $ruta (${p}%) esta semana.")
        fi
    done
}

analizar_actualizaciones() {
    echo "      Actualizaciones pendientes:"
    local n
    n="$(apt list --upgradable 2>/dev/null | grep -c upgradable || true)"
    if [[ "$n" =~ ^[0-9]+$ && "$n" -gt 0 ]]; then
        scs_warn "$n paquete(s) con actualización disponible."
        PLAN+=("Actualizar con calma: sudo apt update && sudo apt upgrade ($n paquetes).")
    else
        echo "      Sin actualizaciones pendientes según la caché de apt."
        echo "      Ojo: esto no corre apt update, solo lee la caché."
    fi
}

analizar_servicios() {
    echo "      Servicios con error:"
    local fallidos
    fallidos="$(systemctl --failed --no-legend --plain 2>/dev/null | awk '{print $1}')"
    if [[ -n "$fallidos" ]]; then
        echo "$fallidos" | sed 's/^/      /'
        scs_warn "Hay servicios fallidos. Revisa: systemctl status <servicio>"
        PLAN+=("Revisar servicios fallidos antes de culpar a la tostadora.")
    else
        echo "      Ningún servicio fallido. Bien."
    fi
}

estado() {
    echo "      A ver, tostadora, qué traes hoy..."
    echo
    echo "      Sistema:  $(uname -srm)"
    echo "      Nodo:     $(hostname)"
    echo "      Encendido: $(uptime -p 2>/dev/null | sed 's/^up //')"
    echo "      CPU:      $(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2- | sed 's/^ //') ($(nproc) hilos)"
    free -m | awk 'NR==2 {printf "      RAM:      %s MB / %s MB (%.1f%%)\n", $3, $2, ($3/$2)*100}'
    local ram_pct
    ram_pct="$(free -m | awk 'NR==2 {printf "%d", ($3/$2)*100}')"
    if [[ "$ram_pct" -ge 85 ]]; then
        PLAN+=("RAM al ${ram_pct}%: cierra lo que pese o revisa con XentinelX.")
    fi
    echo
    analizar_discos
    echo
    analizar_actualizaciones
    echo
    analizar_servicios
    echo
    echo "      El plan, sin vueltas:"
    if [[ "${#PLAN[@]}" -eq 0 ]]; then
        scs_ok "La tostadora está sana. No toques nada, sigue trabajando."
    else
        local i=1
        for paso in "${PLAN[@]}"; do
            echo "      $i. $paso"
            i=$((i+1))
        done
        scs_warn "Hay tarea, pero hay plan. En ese orden."
    fi
    scs_fin_ok
    exit 0
}

case "$MODO" in
    status|estado)          estado ;;
    disks|discos)          analizar_discos; scs_fin_ok ;;
    updates|actualizaciones) analizar_actualizaciones; scs_fin_ok ;;
    services|servicios)       analizar_servicios; scs_fin_ok ;;
    *)
        scs_warn "Modo no permitido: $MODO"
        echo "      Modos: status, disks, updates, services"
        echo "FIN: ERROR"
        exit 2
        ;;
esac
