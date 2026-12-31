#!/usr/bin/env bash
# ============================================================
#  Archivo:     scs_pnx_boot_doctor.sh  [BOOT-DOCTOR-SOMBRA-V2]
#  Descripción: PrimeNodeX audita tiempos de arranque, servicios
#               lentos, kernels y presión de /boot. Solo lectura.
#  Ruta:        TrinityOX/pnx/bio_chassis/scs_pnx_boot_doctor.sh
#  Contrato:    scs_lib 2.0.1 · scs.result/1 · pnx.boot_doctor
#  Entrada:     ninguna. Root: no. Red: no.
#  Escritura:   solo el resultado interno en sombra (abajo).
#  Salida:      ok 0 · finding 10 · not_validated 20
#               not_installed 21 · permission_denied 22
#               invalid_input 23 · error 1
#  Sombra:      evidencia a logs/resultados/pnx.boot_doctor.json
#               dentro de SCS; nunca JSON en la terminal. El
#               Plan Guiado aún no la consume.
# ============================================================
set -u

SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../../.." && pwd)"  # ESTRUCTURA-PNX-V1

# La librería del contrato puede vivir junto a TrinityOX o en core/lib
# según el punto del repo; se busca por ruta real, nunca se adivina.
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
# interno en sombra, no a la terminal visible.
export SCS_IA="pnx"
export SCS_ACTION_ID="pnx.boot_doctor"
if [[ "${SCS_APP:-0}" == "1" && -z "${SCS_RESULT_FILE:-}" ]]; then
    export SCS_RESULT_FILE="$SCS_ROOT/logs/resultados/pnx.boot_doctor.json"
fi
# shellcheck disable=SC1090
source "$LIB"

scs_init pnx pnx.boot_doctor "Arranque y kernels" || exit $?
scs_install_traps
scs_header

if [[ $# -ne 0 ]]; then
    scs_finish invalid_input entrada.no_declarada \
        "Esta revisión no recibe datos de entrada" \
        "Ejecutarla sin argumentos"
    exit $?
fi

# Umbral explícito: servicio lento = 10 s o más en systemd-analyze blame.
UMBRAL_LENTO_S=10
UMBRAL_BOOT_PCT=85
BOOT_DIR="${SCS_BOOT_DOCTOR_BOOT_DIR:-/boot}"

HALLAZGO=0
NO_VALIDADO=0
SIN_PERMISO=0
SEVERIDAD="info"
PASOS=()
SIGUIENTE=""

registrar_hallazgo() {
    HALLAZGO=1
    if [[ "$SEVERIDAD" == "info" || "$SEVERIDAD" == "low" ]]; then
        SEVERIDAD="medium"
    fi
}

# --- Tiempos de arranque ------------------------------------------------------
if scs_require_cmd systemd-analyze; then
    ANALYZE="$SCS_CMD_PATH"
    tiempo_boot="$("$ANALYZE" time 2>/dev/null | head -n 1 || true)"
    blame="$("$ANALYZE" blame 2>/dev/null || true)"

    if [[ -n "$tiempo_boot" ]]; then
        scs_info "Tiempo de inicio: $tiempo_boot"
        scs_evidence boot.timing info "Tiempo de arranque medido" "$tiempo_boot"
    fi

    if [[ -n "$blame" ]]; then
        scs_info "Top 5 servicios que más retrasan el arranque:"
        printf '%s\n' "$blame" | head -n 5 | while IFS= read -r linea; do
            scs_info "  $linea"
        done

        # Normaliza duraciones (ms, s, min+s) a segundos y lista las
        # que alcanzan el umbral, máximo 5, como "servicio=segundos".
        lentos="$(printf '%s\n' "$blame" | awk -v umbral="$UMBRAL_LENTO_S" '
            {
                dur = -1; svc = ""
                if ($1 ~ /^[0-9]+min$/ && $2 ~ /^[0-9]+(\.[0-9]+)?s$/) {
                    min = $1; sub(/min$/, "", min)
                    seg = $2; sub(/s$/, "", seg)
                    dur = min * 60 + seg; svc = $3
                } else if ($1 ~ /^[0-9]+(\.[0-9]+)?s$/) {
                    seg = $1; sub(/s$/, "", seg)
                    dur = seg + 0; svc = $2
                } else if ($1 ~ /^[0-9]+ms$/) {
                    ms = $1; sub(/ms$/, "", ms)
                    dur = ms / 1000; svc = $2
                }
                if (dur >= umbral + 0 && svc != "") {
                    printf "%s=%.1fs\n", svc, dur
                    n++
                    if (n >= 5) exit
                }
            }')"

        if [[ -n "$lentos" ]]; then
            lista="$(printf '%s\n' "$lentos" | paste -sd ', ' -)"
            scs_warn "Servicios con demora alta en el arranque: $lista"
            scs_evidence boot.slow_service medium \
                "Servicio(s) de arranque de ${UMBRAL_LENTO_S} s o más" "$lista"
            registrar_hallazgo
            PASOS+=("Revisar el servicio lento indicado antes de tocar nada; no desactivarlo sin confirmar qué hace.")
            SIGUIENTE="Revisar el servicio lento indicado"
        fi
    else
        scs_no_validado "Sin datos de servicios de arranque"
        scs_evidence boot.timing_unavailable medium \
            "No se pudieron leer los tiempos por servicio" \
            "systemd-analyze blame no devolvió datos"
        NO_VALIDADO=1
    fi

    if [[ -z "$tiempo_boot" && -z "$blame" ]]; then
        : # ya quedó registrado como no validado arriba
    fi
else
    codigo_dep=$?
    if [[ "$codigo_dep" -eq 22 ]]; then
        scs_no_validado "systemd-analyze existe sin permiso de ejecución"
        scs_evidence boot.timing_unavailable medium \
            "Sin permiso para medir el arranque" \
            "systemd-analyze existe pero no es ejecutable"
        SIN_PERMISO=1
    else
        scs_no_validado "systemd-analyze no disponible en este entorno"
        scs_evidence boot.timing_unavailable medium \
            "No se pudo medir el arranque" \
            "Falta systemd-analyze; no se concluye que esté bien"
        NO_VALIDADO=1
    fi
fi

# --- Kernel activo e instalados (informativo) ---------------------------------
if scs_require_cmd uname; then
    kernel_actual="$("$SCS_CMD_PATH" -r 2>/dev/null || true)"
    [[ -n "$kernel_actual" ]] && scs_info "Kernel activo: $kernel_actual"
fi

total_kernels=0
if [[ -d "$BOOT_DIR" ]]; then
    for imagen in "$BOOT_DIR"/vmlinuz-*; do
        [[ -e "$imagen" ]] || continue
        total_kernels=$((total_kernels + 1))
    done
fi

if [[ "$total_kernels" -gt 0 ]]; then
    scs_info "Kernels instalados en /boot: $total_kernels"
    # Tener 3 kernels en Debian puede ser normal: dato, no hallazgo.
    scs_evidence boot.kernels info \
        "Kernels instalados: $total_kernels" \
        "Dato informativo; solo preocupa si /boot tiene poco espacio"
else
    scs_no_validado "No se pudieron contar los kernels de /boot"
    scs_evidence boot.kernels_unavailable low \
        "Kernels no validados" "Sin imágenes vmlinuz legibles en /boot"
    NO_VALIDADO=1
fi

# --- Presión de la partición /boot ---------------------------------------------
uso_boot=""
if scs_require_cmd df; then
    uso_boot="$("$SCS_CMD_PATH" -P "$BOOT_DIR" 2>/dev/null \
        | awk 'NR==2 {gsub(/%/, "", $5); print $5}' || true)"
fi

if [[ "$uso_boot" =~ ^[0-9]+$ ]]; then
    scs_info "Uso de /boot: ${uso_boot}%"
    if [[ "$uso_boot" -ge "$UMBRAL_BOOT_PCT" ]]; then
        scs_warn "La partición /boot está al ${uso_boot}% de capacidad"
        sev="medium"
        [[ "$uso_boot" -ge 95 ]] && sev="high"
        scs_evidence boot.partition_pressure "$sev" \
            "/boot al ${uso_boot}% de capacidad" \
            "Umbral de atención: ${UMBRAL_BOOT_PCT}%"
        registrar_hallazgo
        [[ "$sev" == "high" ]] && SEVERIDAD="high"
        PASOS+=("Liberar espacio en /boot con confirmación manual antes de la próxima actualización del kernel.")
        [[ -z "$SIGUIENTE" ]] && SIGUIENTE="Liberar espacio en /boot con confirmación"
    else
        scs_evidence boot.partition info \
            "Uso de /boot: ${uso_boot}%" "Por debajo del umbral de atención"
    fi
else
    scs_no_validado "No se pudo medir el uso de /boot"
    scs_evidence boot.partition_unavailable low \
        "Uso de /boot no validado" "df no devolvió un porcentaje legible"
    NO_VALIDADO=1
fi

# --- Cierre: hallazgo manda sobre no validado -----------------------------------
if [[ "${#PASOS[@]}" -gt 0 ]]; then
    i=1
    for paso in "${PASOS[@]}"; do
        printf 'PASO %d: %s\n' "$i" "$paso"
        i=$((i + 1))
    done
fi

if [[ "$HALLAZGO" -eq 1 ]]; then
    scs_finish finding pnx.boot_doctor.atencion \
        "El arranque requiere revisión" "$SIGUIENTE" "$SEVERIDAD"
    exit $?
fi

if [[ "$SIN_PERMISO" -eq 1 ]]; then
    scs_finish permission_denied pnx.boot_doctor.sin_permiso \
        "No se pudo validar el arranque por permiso" \
        "Revisar el permiso de systemd-analyze" medium
    exit $?
fi

if [[ "$NO_VALIDADO" -eq 1 ]]; then
    scs_finish not_validated pnx.boot_doctor.no_validado \
        "Arranque no validado por completo" \
        "Repetir la revisión cuando haya datos de arranque" medium
    exit $?
fi

scs_ok "Tiempos de arranque y kernels en orden. Sin acciones pendientes."
scs_finish ok pnx.boot_doctor.ok "Arranque en orden" "" info
exit $?
