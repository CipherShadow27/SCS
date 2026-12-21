#!/usr/bin/env bash
# SALUD-MANADA-PNX-V1 Codename: PACKHEALTH — audita discos, espacio y SMART sin root; SMART completo es pkexec separado en UI. Solo lectura.
# ============================================================
#  Archivo:     scs_pnx_disk_health.sh
#  Descripción: PrimeNodeX audita salud física SMART de discos,
#               espacio en particiones y errores I/O (Fase 1).
#               Declara NO VALIDADO sin root o sin soporte SMART.
#  Autor:       CypherWolf / BigShadow Labs
#  Ruta:        TrinityOX/pnx/scs_pnx_disk_health.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#             Soporta SCS_APP=1 (salida plana sin ANSI ni emojis).
#  Salida: 0 ok (silencio en Génesis), 1 error, 2 alerta/plan, 3 falta lib.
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
ALERTA_REAL=0

# Funciones auxiliares de salida respetando SCS_APP=1
log_info() {
    if [[ "$MODO_APP" == "1" ]]; then
        echo "[..] $1"
    else
        echo -e "      $1"
    fi
}

log_ok() {
    if [[ "$MODO_APP" == "1" ]]; then
        echo "[OK] $1"
    else
        scs_ok "$1"
    fi
}

log_warn() {
    ALERTA_REAL=1
    if [[ "$MODO_APP" == "1" ]]; then
        echo "[!!] $1"
    else
        scs_warn "$1"
    fi
}

if [[ "$MODO_APP" != "1" ]]; then
    scs_header "PrimeNodeX" "scs_pnx_disk_health.sh"
    echo -e "        ╔══════════════════════════════════════════════════╗"
    echo -e "        ║       PrimeNodeX – Salud de Discos y SMART       ║"
    echo -e "        ╚══════════════════════════════════════════════════╝"
    echo
else
    echo "=== PrimeNodeX | Salud de Discos y SMART ==="
fi

auditar_discos_smart() {
    log_info "Inventario de bloques físicos:"
    lsblk -d -n -o NAME,MODEL,SIZE,ROTA,TRAN 2>/dev/null | while IFS= read -r linea; do
        log_info "Disco: $linea"
    done

    local discos
    discos=$(lsblk -d -n -o NAME,TYPE 2>/dev/null | awk '$2=="disk" {print "/dev/"$1}')

    if [[ -z "$discos" ]]; then
        log_info "SMART: NO VALIDADO (no se detectaron dispositivos de bloque)."
        return 0
    fi

    # IA-COLECTIVA-V2: smartctl vive en /usr/sbin, fuera del PATH de usuario.
    SMARTCTL=""; for _c in "$(command -v smartctl 2>/dev/null)" /usr/sbin/smartctl /sbin/smartctl /usr/bin/smartctl /bin/smartctl; do [ -n "$_c" ] && [ -x "$_c" ] && SMARTCTL="$_c" && break; done
    if [[ -z "$SMARTCTL" ]]; then
        log_info "SMART: NO VALIDADO (smartctl no encontrado en PATH ni /usr/sbin; verifica smartmontools)."
        PLAN+=("Instalar smartmontools desde el repositorio oficial y repetir.")
        return 0
    fi
    log_info "SMART: herramienta detectada en $SMARTCTL."

    for dev in $discos; do
        local salida_smart
        salida_smart=$("$SMARTCTL" -H -A "$dev" 2>&1 || true)

        # Caso 1: Sin privilegios de root para abrir /dev/sdX
        if echo "$salida_smart" | grep -qiE "Permission denied|Operation not permitted"; then
            log_info "SMART $dev: NO VALIDADO (requiere elevación controlada vía Polkit)."
            continue
        fi

        # Caso 2: Dispositivo sin soporte SMART (USB genérico, SD, disco virtual)
        if echo "$salida_smart" | grep -qiE "Unavailable|not support|Unknown USB bridge|Device does not support SMART"; then
            log_info "SMART $dev: NO VALIDADO (dispositivo sin soporte SMART en controlador)."
            continue
        fi

        # Caso 3: Lectura SMART válida
        local salud
        salud=$(echo "$salida_smart" | grep -iE "SMART overall-health|SMART Health Status" | awk -F: '{print $2}' | xargs)
        if [[ -z "$salud" ]]; then
            log_info "SMART $dev: NO VALIDADO (respuesta no concluyente del controlador)."
            continue
        fi

        if echo "$salud" | grep -qiE "PASSED|OK"; then
            log_ok "SMART $dev: $salud"
        else
            log_warn "SMART $dev: FALLO CRÍTICO ($salud)"
            PLAN+=("URGENTE: Respaldar datos de $dev de inmediato (SMART reporta $salud).")
        fi

        # Revisar desgaste físico (sectores reasignados o pendientes)
        local reallocated pending uncorrectable
        reallocated=$(echo "$salida_smart" | awk '/Reallocated_Sector_Ct/ {print $10}' | head -n 1)
        pending=$(echo "$salida_smart" | awk '/Current_Pending_Sector/ {print $10}' | head -n 1)
        uncorrectable=$(echo "$salida_smart" | awk '/Offline_Uncorrectable/ {print $10}' | head -n 1)

        if [[ "${reallocated:-0}" -gt 0 ]] || [[ "${pending:-0}" -gt 0 ]] || [[ "${uncorrectable:-0}" -gt 0 ]]; then
            log_warn "SMART $dev: sectores dañados detectados (Reasignados: ${reallocated:-0}, Pendientes: ${pending:-0}, No corregibles: ${uncorrectable:-0})."
            PLAN+=("Vigilar $dev: presenta sectores físicos dañados; programa un respaldo preventivo.")
        else
            log_ok "SMART $dev: integridad de sectores limpia (0 reasignados / 0 pendientes)."
        fi

        # Temperatura SMART
        local temp
        temp=$(echo "$salida_smart" | awk '/Temperature_Celsius|Airflow_Temperature/ {print $10}' | head -n 1)
        if [[ "$temp" =~ ^[0-9]+$ ]]; then
            log_info "Temperatura $dev: ${temp}C"
            if [[ "$temp" -ge 50 ]]; then
                log_warn "Temperatura elevada en $dev (${temp}C)."
                PLAN+=("Revisar ventilación del equipo: $dev opera a ${temp}C.")
            fi
        fi
    done
}

auditar_espacio_y_kernel() {
    # 1. Saturación de particiones montadas
    while IFS= read -r linea; do
        local uso_pct punto_montaje disp
        uso_pct=$(echo "$linea" | awk '{print $5}' | tr -d '%')
        disp=$(echo "$linea" | awk '{print $4}')
        punto_montaje=$(echo "$linea" | awk '{print $6}')

        if [[ "$uso_pct" -ge 95 ]]; then
            log_warn "Partición crítica casi llena: $punto_montaje al ${uso_pct}% (Libre: $disp)."
            PLAN+=("Liberar espacio urgente en $punto_montaje (solo queda $disp libre).")
        elif [[ "$uso_pct" -ge 85 ]]; then
            log_info "Espacio en $punto_montaje: ${uso_pct}% usado (Libre: $disp)."
            PLAN+=("Limpiar archivos temporales o caché en $punto_montaje (${uso_pct}% ocupado).")
        fi
    done < <(df -hP -x tmpfs -x devtmpfs -x squashfs 2>/dev/null | awk 'NR>1 && $1 ~ /^\/dev\// && $6 !~ /^\/(etc|run|proc|sys|dev)(\/|$)/')

    # 2. Errores reales de lectura/escritura (I/O) en el kernel
    local io_errs=""
    if command -v journalctl >/dev/null 2>&1; then
        io_errs=$(journalctl -k -n 200 --no-pager 2>/dev/null | grep -iE "I/O error|blk_update_request|Buffer I/O error" | tail -n 2 || true)
    fi
    if [[ -z "$io_errs" ]]; then
        io_errs=$(dmesg 2>/dev/null | grep -iE "I/O error|blk_update_request|Buffer I/O error" | tail -n 2 || true)
    fi

    if [[ -n "$io_errs" ]]; then
        log_warn "Errores de lectura/escritura (I/O) detectados en el kernel."
        PLAN+=("Respaldar datos importantes y verificar estado del disco/cable SATA.")
    else
        log_ok "Sin errores de I/O recientes en el registro del kernel."
    fi
}

auditar_discos_smart
auditar_espacio_y_kernel

if [[ "$MODO_APP" != "1" ]]; then
    echo
    echo "      El plan de PrimeNodeX:"
else
    echo "--- PLAN PRIMENODEX ---"
fi

if [[ "${#PLAN[@]}" -eq 0 ]]; then
    log_ok "Salud de almacenamiento estable. Sin acciones pendientes."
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
# Devuelve código 2 si hay una alerta real que justifique mostrar tarjeta en Génesis, o 0 si todo está bien
exit $([[ "$ALERTA_REAL" -eq 1 ]] && echo 2 || echo 0)
