#!/usr/bin/env bash
# ============================================================
#  Archivo:     scs_pnx_boot_doctor.sh
#  Descripción: PrimeNodeX audita tiempos de arranque, servicios
#               lentos y kernels instalados sin requerir root.
#  Autor:       CypherWolf / BigShadow Labs
#  Ruta:        TrinityOX/pnx/scs_pnx_boot_doctor.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#  Privilegios: 100% usuario normal (sin sudo/root).
#  Salida: 0 ok, 1 error, 2 atención, 3 falta la librería.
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

scs_banner "PrimeNodeX" "scs_pnx_boot_doctor.sh" "PrimeNodeX – Auditoría de Arranque y Kernel"

auditar_arranque() {
    if command -v systemd-analyze >/dev/null 2>&1; then
        local tiempo_boot
        tiempo_boot=$(systemd-analyze time 2>/dev/null | head -n 1 || true)
        if [[ -n "$tiempo_boot" ]]; then
            log_info "Tiempo de inicio: $tiempo_boot"
        fi

        log_info "Top 5 servicios que más retrasan el arranque:"
        local top_lentos
        top_lentos=$(systemd-analyze blame 2>/dev/null | head -n 5 || true)
        if [[ -n "$top_lentos" ]]; then
            echo "$top_lentos" | while IFS= read -r l; do
                log_info "  $l"
            done

            local muy_lento
            muy_lento=$(echo "$top_lentos" | awk '$1 ~ /^[1-9][0-9]+\.[0-9]+s$/ || $1 ~ /^[0-9]+min/ {print $2 " (" $1 ")"}' | paste -sd ", " - || true)
            if [[ -n "$muy_lento" ]]; then
                log_warn "Servicios con demora alta en el arranque: $muy_lento"
                ALERTA=1
                PLAN+=("Arranque lento por: $muy_lento. Revisa con 'systemctl status <servicio>' antes de tocar nada.")
            fi
        fi
    else
        log_info "systemd-analyze no disponible en este entorno."
    fi

    local kernel_actual total_kernels
    kernel_actual=$(uname -r)
    log_info "Kernel activo: $kernel_actual"

    total_kernels=$(ls -1 /boot/vmlinuz-* 2>/dev/null | wc -l | tr -d ' ')
    if [[ "${total_kernels:-0}" -gt 0 ]]; then
        log_info "Kernels instalados en /boot ($total_kernels):"
        ls -1 /boot/vmlinuz-* 2>/dev/null | while IFS= read -r k; do
            log_info "  $(basename "$k")"
        done

        if [[ "$total_kernels" -ge 3 ]]; then
            log_warn "Tienes $total_kernels kernels instalados ocupando espacio en /boot."
            ALERTA=1
            PLAN+=("Eliminar kernels antiguos no utilizados ('sudo apt autoremove --purge' tras verificar estabilidad).")
        fi
    fi

    if mountpoint -q /boot 2>/dev/null; then
        local uso_boot
        uso_boot=$(df -h /boot | awk 'NR==2 {print $5}' | tr -d '%')
        log_info "Uso de partición /boot: ${uso_boot}%"
        if [[ "${uso_boot:-0}" -ge 85 ]]; then
            log_warn "La partición /boot está al ${uso_boot}% de capacidad."
            ALERTA=1
            PLAN+=("Libera espacio en /boot de inmediato para evitar fallos al actualizar el kernel.")
        fi
    fi
}

auditar_arranque

if [[ "${#PLAN[@]}" -eq 0 ]]; then
    log_ok "Tiempos de arranque y kernels en orden. Sin acciones pendientes."
else
    i=1
    for paso in "${PLAN[@]}"; do
        echo "PASO $i: $paso"
        i=$((i+1))
    done
fi

[[ "$ALERTA" -eq 1 ]] && scs_fin_atencion || scs_fin_ok
exit $([[ "$ALERTA" -eq 1 ]] && echo 2 || echo 0)
