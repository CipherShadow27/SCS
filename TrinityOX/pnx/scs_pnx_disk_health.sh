#!/usr/bin/env bash
# ============================================================
#  Archivo:     scs_pnx_disk_health.sh
#  Descripción: PrimeNodeX audita salud física SMART de discos,
#               espacio en particiones y errores I/O (Fase 1).
#               Declara NO VALIDADO sin root o sin soporte SMART.
#  Autor:       CypherWolf / BigShadow Labs
#  Ruta:        TrinityOX/pnx/scs_pnx_disk_health.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#  Salida: 0 ok, 1 error, 2 alerta/plan, 3 falta lib.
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

scs_banner "PrimeNodeX" "scs_pnx_disk_health.sh" "PrimeNodeX – Salud de Discos y SMART"

auditar_discos_smart() {

    log_info "Inventario de bloques físicos:"
    lsblk -d -n -o NAME,MODEL,SIZE,ROTA,TRAN 2>/dev/null | while IFS= read -r linea; do
        log_info "Disco: $linea"
    done

    local discos
    discos=$(lsblk -d -n -o NAME,TYPE 2>/dev/null | awk '$2=="disk" {print "/dev/"$1}')

    if [[ -z "$discos" ]]; then
        scs_no_validado "no se detectaron dispositivos de bloque."
        return 0
    fi

SMARTCTL_BIN=$(PATH="$PATH:/usr/sbin:/sbin" command -v smartctl)
    if [[ -z "$SMARTCTL_BIN" ]]; then
        scs_no_validado "smartmontools no instalado."
        PLAN+=("Instalar smartmontools para habilitar lectura de atributos SMART.")
        return 0
    fi

    for dev in $discos; do
        local salida_smart
        salida_smart=$(smartctl -H -A "$dev" 2>&1 || true)

        if echo "$salida_smart" | grep -qiE "Unavailable|not support|Unknown USB bridge|Device does not support SMART"; then
            local salida_sat
            salida_sat=$(smartctl -d sat -H -A "$dev" 2>&1 || true)

          if ! echo "$salida_sat" | grep -qiE "Unavailable|not support|Unknown USB bridge|Device does not support SMART|Read Device Identity failed"; then
                salida_smart="$salida_sat"
            fi
        fi

        if echo "$salida_smart" | grep -qiE "Permission denied|Operation not permitted"; then
            scs_no_validado "SMART $dev requiere elevación controlada (usa 'SMART completo')."
            continue
        fi

        if echo "$salida_smart" | grep -qiE "Unavailable|not support|Unknown USB bridge|Device does not support SMART"; then
            scs_no_validado "SMART $dev sin soporte en controlador."
            continue
        fi

        local salud
        salud=$(echo "$salida_smart" | grep -iE "SMART overall-health|SMART Health Status" | awk -F: '{print $2}' | xargs)
        if [[ -z "$salud" ]]; then
            scs_no_validado "SMART $dev respuesta no concluyente del controlador."
            continue
        fi

        if echo "$salud" | grep -qiE "PASSED|OK"; then
            log_ok "SMART $dev: $salud"
        else
            log_warn "SMART $dev: FALLO CRÍTICO ($salud)"
            ALERTA=1
            PLAN+=("URGENTE: Respaldar datos de $dev de inmediato (SMART reporta $salud).")
        fi

        local reallocated pending
        reallocated=$(echo "$salida_smart" | awk '/Reallocated_Sector_Ct/ {print $10}' | head -n 1)
        pending=$(echo "$salida_smart" | awk '/Current_Pending_Sector/ {print $10}' | head -n 1)

        if [[ "${reallocated:-0}" -gt 0 ]] || [[ "${pending:-0}" -gt 0 ]]; then
            log_warn "SMART $dev: sectores dañados detectados (Reasignados: ${reallocated:-0}, Pendientes: ${pending:-0})."
            ALERTA=1
            PLAN+=("Vigilar $dev: presenta sectores físicos dañados; programa un respaldo preventivo.")
        else
            log_ok "SMART $dev: integridad de sectores limpia (0 reasignados / 0 pendientes)."
        fi

        local temp
        temp=$(echo "$salida_smart" | awk '/Temperature_Celsius|Airflow_Temperature/ {print $10}' | head -n 1)
        if [[ "$temp" =~ ^[0-9]+$ ]]; then
            log_info "Temperatura $dev: ${temp}C"
            if [[ "$temp" -ge 52 ]]; then
                log_warn "Temperatura elevada en $dev (${temp}C)."
                ALERTA=1
                PLAN+=("Revisar ventilación del equipo: $dev opera a ${temp}C.")
            fi
        fi
    done
}

auditar_espacio_y_kernel() {
    while IFS= read -r linea; do
        local uso_pct punto_montaje disp
        uso_pct=$(echo "$linea" | awk '{print $5}' | tr -d '%')
        disp=$(echo "$linea" | awk '{print $4}')
        punto_montaje=$(echo "$linea" | awk '{print $6}')

        if [[ "$uso_pct" -ge 90 ]]; then
            log_warn "Partición crítica casi llena: $punto_montaje al ${uso_pct}% (Libre: $disp)."
            ALERTA=1
            PLAN+=("Liberar espacio urgente en $punto_montaje (solo queda $disp libre).")
        elif [[ "$uso_pct" -ge 82 ]]; then
            log_info "Espacio en $punto_montaje: ${uso_pct}% usado (Libre: $disp)."
            PLAN+=("Limpiar archivos temporales o caché en $punto_montaje (${uso_pct}% ocupado).")
        fi
    done < <(df -h -x tmpfs -x devtmpfs -x squashfs 2>/dev/null | awk 'NR>1')

    local io_errs=""
    if command -v journalctl >/dev/null 2>&1; then
        io_errs=$(journalctl -k -n 200 --no-pager 2>/dev/null | grep -iE "I/O error|blk_update_request|Buffer I/O error" | tail -n 2 || true)
    fi
    if [[ -z "$io_errs" ]]; then
        io_errs=$(dmesg 2>/dev/null | grep -iE "I/O error|blk_update_request|Buffer I/O error" | tail -n 2 || true)
    fi

    if [[ -n "$io_errs" ]]; then
        log_warn "Errores de lectura/escritura (I/O) detectados en el kernel."
        ALERTA=1
        PLAN+=("Respaldar datos importantes y verificar estado del disco/cable SATA.")
    else
        log_ok "Sin errores de I/O recientes en el registro del kernel."
    fi
}

auditar_discos_smart
auditar_espacio_y_kernel

if [[ "${#PLAN[@]}" -eq 0 ]]; then
    log_ok "Salud de almacenamiento estable. Sin acciones pendientes."
else
    i=1
    for paso in "${PLAN[@]}"; do
        echo "PASO $i: $paso"
        i=$((i+1))
    done
fi

[[ "$ALERTA" -eq 1 ]] && scs_fin_atencion || scs_fin_ok
exit $([[ "$ALERTA" -eq 1 ]] && echo 2 || echo 0)
