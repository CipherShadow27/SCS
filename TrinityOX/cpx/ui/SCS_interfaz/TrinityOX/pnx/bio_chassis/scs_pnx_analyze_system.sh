#!/usr/bin/env bash
# ============================================================
#  Archivo:     scs_pnx_analyze_system.sh  [ANALYZE-PNX-V1]
#  Descripción: PrimeNodeX resume el chasis: sistema, CPU,
#               RAM y servicios fallidos. Solo lectura.
#  Ruta:        TrinityOX/pnx/bio_chassis/scs_pnx_analyze_system.sh
#  Contrato:    scs_lib 2.0.1 · scs.result/1 ·
#               pnx.analyze_system
#  Entrada:     ninguna (status/estado heredado se acepta).
#  Root: no. Red: no.
#  Escritura:   solo el resultado interno logs/resultados/
#               pnx.analyze_system.json dentro de SCS.
#  Salida:      ok 0 · finding 10 · not_validated 20
#               invalid_input 23 · error 1
#  Sin duplicar: actualizaciones las revisa cyber_hygiene,
#               discos/SMART Salud de la manada y SMART
#               completo, arranque boot_doctor. Aquí no se
#               repiten APT, df ni smartctl.
#  Regla SCS:   solo terminal embebida, sin notify/GUI/
#               clear/read. Sin hostname en la evidencia.
# ============================================================
set -u

SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../../.." && pwd)"  # ESTRUCTURA-PNX-V1

LIB=""
for candidata in \
    "$SCS_SCRIPT_DIR/../scs_lib.sh" \
    "$SCS_ROOT/TrinityOX/scs_lib.sh" \
    "$SCS_ROOT/core/lib/scs_lib.sh" \
    "$SCS_SCRIPT_DIR/scs_lib.sh"; do
    if [[ -r "$candidata" ]]; then
        LIB="$candidata"
        break
    fi
done
if [[ -z "$LIB" ]]; then
    printf '[!!] Falta la librería del contrato scs_lib.sh\n' >&2
    printf 'FIN: NO INSTALADO\n' >&2
    exit 21
fi

# Identidad declarada antes de cargar la librería: jamás
# general/sin_declarar. Dentro de SCS el resultado va a archivo
# interno, nunca JSON en la terminal visible.
export SCS_IA="pnx"
export SCS_ACTION_ID="pnx.analyze_system"
if [[ "${SCS_APP:-0}" == "1" && -z "${SCS_RESULT_FILE:-}" ]]; then
    export SCS_RESULT_FILE="$SCS_ROOT/logs/resultados/pnx.analyze_system.json"
    mkdir -p -- "$(dirname -- "$SCS_RESULT_FILE")" 2>/dev/null || true
fi
# shellcheck disable=SC1090
source "$LIB"

scs_init pnx pnx.analyze_system "Resumen del chasis" || exit $?
scs_install_traps
scs_header

# Entrada declarada: ninguna. status/estado es el modo heredado
# del botón Inicializar BIO-CHASSIS y sigue aceptado; los modos
# viejos disks/updates/services ya no corren aquí porque esos
# sensores tienen dueño propio y duplicarían evidencia.
if [[ $# -gt 1 ]]; then
    scs_finish invalid_input entrada.no_declarada \
        "Esta revisión no recibe datos de entrada" \
        "Ejecutarla sin argumentos"
    exit $?
fi
case "${1:-status}" in
    status|estado) ;;
    *)
        scs_finish invalid_input entrada.no_declarada \
            "Modo no permitido en el resumen del chasis" \
            "Usar Inicializar BIO-CHASSIS, Salud de la manada o SMART completo según lo que busques"
        exit $?
        ;;
esac

PROC="${SCS_ANALYZE_PROC:-/proc}"
HALLAZGO=0
NO_VALIDADO=0
SEVERIDAD="info"
PASOS=()
SIGUIENTE=""

registrar_hallazgo() {
    # $1 = severidad del hallazgo (medium|high)
    HALLAZGO=1
    if [[ "$1" == "high" ]]; then
        SEVERIDAD="high"
    elif [[ "$SEVERIDAD" == "info" || "$SEVERIDAD" == "low" ]]; then
        SEVERIDAD="medium"
    fi
}

# --- Identidad del chasis (sin hostname) --------------------------------------
kernel="$(uname -srm 2>/dev/null || printf 'no validado')"
cpu_modelo="$(grep -m1 'model name' "$PROC/cpuinfo" 2>/dev/null \
    | cut -d: -f2- | sed 's/^ *//')"
[[ -n "$cpu_modelo" ]] || cpu_modelo="CPU no validada"
cpu_hilos="$(grep -c '^processor' "$PROC/cpuinfo" 2>/dev/null || printf '0')"
[[ "$cpu_hilos" =~ ^[0-9]+$ ]] || cpu_hilos=0

up_seg="$(awk '{printf "%d", $1}' "$PROC/uptime" 2>/dev/null || printf '0')"
[[ "$up_seg" =~ ^[0-9]+$ ]] || up_seg=0
up_dias=$((up_seg / 86400))
up_horas=$(((up_seg % 86400) / 3600))
up_min=$(((up_seg % 3600) / 60))
if [[ "$up_dias" -gt 0 ]]; then
    encendido="${up_dias}d ${up_horas}h ${up_min}m"
elif [[ "$up_horas" -gt 0 ]]; then
    encendido="${up_horas}h ${up_min}m"
else
    encendido="${up_min}m"
fi

scs_info "Sistema:   $kernel"
scs_info "Encendido: $encendido"
scs_info "CPU:       $cpu_modelo ($cpu_hilos hilos)"
scs_evidence analyze.system info \
    "Sistema $kernel, encendido $encendido" \
    "CPU: $cpu_modelo ($cpu_hilos hilos)"

# --- RAM desde /proc/meminfo (sin depender de free) ---------------------------
ram_total_kb="$(awk '/^MemTotal:/ {print $2}' "$PROC/meminfo" 2>/dev/null)"
ram_disp_kb="$(awk '/^MemAvailable:/ {print $2}' "$PROC/meminfo" 2>/dev/null)"
if [[ "$ram_total_kb" =~ ^[0-9]+$ && "$ram_disp_kb" =~ ^[0-9]+$ \
        && "$ram_total_kb" -gt 0 ]]; then
    ram_usada_kb=$((ram_total_kb - ram_disp_kb))
    [[ "$ram_usada_kb" -lt 0 ]] && ram_usada_kb=0
    ram_pct=$((ram_usada_kb * 100 / ram_total_kb))
    ram_txt="$((ram_usada_kb / 1024)) MB / $((ram_total_kb / 1024)) MB (${ram_pct}%)"
    scs_info "RAM:       $ram_txt"
    if [[ "$ram_pct" -ge 90 ]]; then
        scs_warn "RAM elevada al ${ram_pct}%."
        scs_evidence analyze.ram_pressure high \
            "RAM al ${ram_pct}%" \
            "Uso $ram_txt según MemAvailable; puede ser presión momentánea de un proceso pesado"
        registrar_hallazgo high
        PASOS+=("Revisar qué proceso consume la RAM antes de cerrar o matar nada a ciegas.")
        SIGUIENTE="Revisar el consumo de RAM"
    elif [[ "$ram_pct" -ge 85 ]]; then
        scs_warn "RAM elevada al ${ram_pct}%."
        scs_evidence analyze.ram_pressure medium \
            "RAM al ${ram_pct}%" \
            "Uso $ram_txt según MemAvailable; puede ser presión momentánea de un proceso pesado"
        registrar_hallazgo medium
        PASOS+=("Revisar qué proceso consume la RAM antes de cerrar o matar nada a ciegas.")
        SIGUIENTE="Revisar el consumo de RAM"
    else
        scs_evidence analyze.ram info \
            "RAM al ${ram_pct}%" "Uso $ram_txt según MemAvailable"
    fi
else
    scs_no_validado "No se pudo leer la RAM de $PROC/meminfo"
    scs_evidence analyze.ram_unavailable medium \
        "RAM no validada" \
        "Faltan MemTotal/MemAvailable; no se concluye que la memoria esté bien"
    NO_VALIDADO=1
fi

# --- Servicios fallidos (único sensor de este resumen) ------------------------
# boot_doctor mira servicios lentos de arranque; aquí solo los
# marcados fallidos ahora. Un oneshot fallido puede ser falso
# positivo: el plan pide verificar antes de tocar nada.
SYSTEMCTL_BIN="${SCS_ANALYZE_SYSTEMCTL_BIN:-systemctl}"
if scs_require_cmd "$SYSTEMCTL_BIN"; then
    SYSTEMCTL="$SCS_CMD_PATH"
    salida_sys="$("$SYSTEMCTL" --failed --no-legend --plain 2>/dev/null)"
    codigo_sys=$?
    fallidos="$(printf '%s\n' "$salida_sys" | awk 'NF {print $1}')"
    if [[ "$codigo_sys" -ne 0 && -z "$fallidos" ]]; then
        scs_no_validado "systemctl no devolvió los servicios fallidos"
        scs_evidence analyze.services_unavailable medium \
            "Servicios fallidos no validados" \
            "systemctl --failed salió con código $codigo_sys; no se concluye que no haya fallos"
        NO_VALIDADO=1
    elif [[ -n "$fallidos" ]]; then
        n_fallidos="$(printf '%s\n' "$fallidos" | grep -c . || true)"
        [[ "$n_fallidos" =~ ^[0-9]+$ ]] || n_fallidos=1
        while IFS= read -r srv; do
            [[ -n "$srv" ]] && scs_warn "Servicio fallido: $srv"
        done <<< "$fallidos"
        lista_fallidos="$(printf '%s' "$fallidos" | paste -sd ', ' -)"
        if [[ "$n_fallidos" -ge 3 ]]; then
            sev_servicios="high"
        else
            sev_servicios="medium"
        fi
        scs_evidence analyze.failed_services "$sev_servicios" \
            "$n_fallidos servicio(s) marcado(s) fallido(s)" \
            "$lista_fallidos; verificar función y estado antes de reiniciar o desactivar, un oneshot puede ser falso positivo"
        registrar_hallazgo "$sev_servicios"
        PASOS+=("Revisar servicios fallidos con: systemctl status <servicio>")
        SIGUIENTE="Verificar los servicios fallidos"
    else
        scs_ok "Ningún servicio fallido."
        scs_evidence analyze.services info \
            "Sin servicios fallidos" ""
    fi
else
    codigo_dep=$?
    scs_no_validado "systemctl no disponible para validar servicios"
    scs_evidence analyze.services_unavailable medium \
        "Servicios fallidos no validados" \
        "Dependencia systemctl no usable (código $codigo_dep); no se concluye que no haya fallos"
    NO_VALIDADO=1
fi

# --- Sin duplicar: cada sensor con su dueño -----------------------------------
scs_info "Actualizaciones: las revisa Higiene en Salud de la manada; no se repiten aquí."
scs_info "Discos y SMART: Salud de la manada y SMART completo; no se repiten aquí."

# --- Cierre: hallazgo manda sobre no validado ---------------------------------
if [[ "${#PASOS[@]}" -gt 0 ]]; then
    i=1
    for paso in "${PASOS[@]}"; do
        printf 'PASO %d: %s\n' "$i" "$paso"
        i=$((i + 1))
    done
fi

if [[ "$HALLAZGO" -eq 1 ]]; then
    scs_finish finding pnx.analyze_system.atencion \
        "El resumen del chasis requiere revisión" \
        "$SIGUIENTE" "$SEVERIDAD"
    exit $?
fi

if [[ "$NO_VALIDADO" -eq 1 ]]; then
    scs_finish not_validated pnx.analyze_system.no_validado \
        "Resumen del chasis no validado por completo" \
        "Repetir Inicializar BIO-CHASSIS cuando el sistema responda" \
        medium
    exit $?
fi

scs_ok "La tostadora está sana. No toques nada, sigue trabajando."
scs_finish ok pnx.analyze_system.ok \
    "Resumen del chasis en orden" "" info
exit $?
