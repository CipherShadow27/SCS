#!/usr/bin/env bash
# SALUD-MANADA-PNX-V1 Codename: BOOTWATCH — audita arranque, servicios lentos y kernels sin root. Solo lectura.
# ============================================================
#  Archivo:     scs_pnx_boot_doctor.sh
#  Descripción: PrimeNodeX audita tiempos de arranque, servicios
#               lentos y kernels instalados sin requerir root.
#  Autor:       CypherWolf / BigShadow Labs
#  Ruta:        TrinityOX/pnx/scs_pnx_boot_doctor.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#  Privilegios: 100% usuario normal (sin sudo/root).
#  Salida: 0 ok, 1 error, 3 falta la librería.
# ============================================================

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

PLAN=()
MODO_APP="${SCS_APP:-0}"
ALERTA=0
if [[ "$MODO_APP" == "1" ]]; then
    NC=""; VERDE=""; GREEN=""; ROJO=""; ROJO2=""; RED=""
    AMARILLO=""; YELLOW=""; PNX=""
fi

log_info() { [[ "$MODO_APP" == "1" ]] && echo "[..] $1" || echo -e "      $1"; }
log_ok()   { [[ "$MODO_APP" == "1" ]] && echo "[OK] $1" || scs_ok "$1"; }
log_warn() { ALERTA=1; [[ "$MODO_APP" == "1" ]] && echo "[!!] $1" || scs_warn "$1"; }


if [[ "$MODO_APP" == "1" ]]; then echo "=== PrimeNodeX | Arranque y kernel ==="; else scs_header "PrimeNodeX" "scs_pnx_boot_doctor.sh"; fi

echo -e "        ╔══════════════════════════════════════════════════╗"
echo -e "        ║               PrimeNodeX – Boot Doctor           ║"
echo -e "        ╚══════════════════════════════════════════════════╝"
echo

auditar_arranque() {
    # 1. Tiempo total de arranque (funciona sin root con systemd-analyze)
    if command -v systemd-analyze >/dev/null 2>&1; then
        local tiempo_boot
        tiempo_boot=$(systemd-analyze time 2>/dev/null | head -n 1 || true)
        if [[ -n "$tiempo_boot" ]]; then
            echo "      Tiempo de inicio del sistema:"
            echo "      $tiempo_boot"
            echo
        fi

        # 2. Top 5 servicios más lentos en el arranque
        echo "      Top 5 servicios que más retrasan el arranque:"
        local top_lentos
        top_lentos=$(systemd-analyze blame 2>/dev/null | head -n 5 || true)
        if [[ -n "$top_lentos" ]]; then
            echo "$top_lentos" | sed 's/^/      /'
            
            # Detectar si algún servicio tarda más de 10 segundos
            local muy_lento
            muy_lento=$(echo "$top_lentos" | awk '$1 ~ /^[1-9][0-9]+\.[0-9]+s$/ || $1 ~ /^[0-9]+min/ {print $2 " (" $1 ")"}' | paste -sd ", " - || true)
            if [[ -n "$muy_lento" ]]; then
                log_warn "Servicios con demora alta en el arranque: $muy_lento"
                PLAN+=("Revisar por qué tardan tanto: $muy_lento (usa 'systemctl status <servicio>').")
            fi
        fi
        echo
    else
        echo "      [..] systemd-analyze no disponible en este entorno."
    fi

    # 3. Kernel activo vs kernels instalados en /boot (sin root)
    local kernel_actual
    kernel_actual=$(uname -r)
    echo "      Kernel activo actualmente: $kernel_actual"

    local total_kernels
    total_kernels=$(ls -1 /boot/vmlinuz-* 2>/dev/null | wc -l | tr -d ' ')
    if [[ "${total_kernels:-0}" -gt 0 ]]; then
        echo "      Kernels instalados en /boot ($total_kernels):"
        ls -1 /boot/vmlinuz-* 2>/dev/null | sed 's|/boot/vmlinuz-|      • |'

        if [[ "$total_kernels" -ge 3 ]]; then
            log_warn "Tienes $total_kernels kernels instalados ocupando espacio en /boot."
            PLAN+=("Eliminar kernels antiguos no utilizados (ejecuta 'sudo apt autoremove --purge' tras verificar estabilidad).")
        fi
    fi

    # 4. Espacio libre en /boot (si es una partición separada suele llenarse rápido)
    if mountpoint -q /boot 2>/dev/null; then
        local uso_boot
        uso_boot=$(df -h /boot | awk 'NR==2 {print $5}' | tr -d '%')
        echo "      [..] Uso de partición /boot: ${uso_boot}%"
        if [[ "${uso_boot:-0}" -ge 85 ]]; then
            log_warn "La partición /boot está al ${uso_boot}% de capacidad."
            PLAN+=("Libera espacio en /boot de inmediato para evitar fallos al actualizar el kernel.")
        fi
    fi
}

auditar_arranque
echo
[[ "$MODO_APP" == "1" ]] && echo "--- PLAN PRIMENODEX ---" || echo "      El plan de PrimeNodeX para el arranque:"
if [[ "${#PLAN[@]}" -eq 0 ]]; then
    log_ok "Tiempos de arranque y kernels en orden. Sin acciones pendientes."
else
    i=1
    for paso in "${PLAN[@]}"; do
        echo "      $i. $paso"
        i=$((i+1))
    done
    log_warn "Aplica estos ajustes para mantener un inicio rápido y limpio."
fi

echo "FIN: OK"
exit $([[ "$ALERTA" -eq 1 ]] && echo 2 || echo 0)
