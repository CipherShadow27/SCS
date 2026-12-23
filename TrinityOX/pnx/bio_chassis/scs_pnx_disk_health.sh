#!/usr/bin/env bash
# ============================================================
#  Archivo:     scs_pnx_disk_health.sh  [DISK-PNX-V1]
#  Descripción: PrimeNodeX revisa discos: espacio, errores
#               I/O y salud SMART. Solo lectura.
#  Ruta:        TrinityOX/pnx/bio_chassis/scs_pnx_disk_health.sh
#  Contrato:    scs_lib 2.0.1 · scs.result/1 ·
#               pnx.disk_health
#  Entrada:     ninguna (Salud de la manada, sin root) o
#               "smart" (SMART completo: root ya elevado por
#               el coordinador, una sola vez para todos los
#               discos; esta librería jamás pide elevación).
#  Root:        solo modo smart, verificado, nunca invocado.
#  Red: no.
#  Escritura:   solo el resultado interno logs/resultados/
#               pnx.disk_health.json dentro de SCS. Si corre
#               elevado, el resultado se entrega al operador
#               (PKEXEC_UID) para que el bus pueda leerlo.
#  Salida:      ok 0 · finding 10 · not_validated 20
#               not_installed 21 · permission_denied 22
#               invalid_input 23 · error 1
#  Sin duplicar: arranque boot_doctor, actualizaciones
#               cyber_hygiene, chasis analyze_system. Aquí
#               no corren APT ni systemctl.
#  Regla SCS:   solo terminal embebida, sin notify/GUI/
#               clear/read. Sin seriales en la evidencia.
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
export SCS_ACTION_ID="pnx.disk_health"
if [[ "${SCS_APP:-0}" == "1" && -z "${SCS_RESULT_FILE:-}" ]]; then
    export SCS_RESULT_FILE="$SCS_ROOT/logs/resultados/pnx.disk_health.json"
    mkdir -p -- "$(dirname -- "$SCS_RESULT_FILE")" 2>/dev/null || true
fi
# shellcheck disable=SC1090
source "$LIB"

scs_init pnx pnx.disk_health "Discos y SMART" || exit $?
scs_install_traps
scs_header

# Cierre único: emite el resultado del contrato y, si este
# proceso corre elevado por pkexec, entrega el archivo al
# operador que lo pidió; si no, quedaría de root y el bus
# (sin root) no podría leer la evidencia.
cerrar() {
    scs_finish "$@"
    local codigo=$?
    if [[ "${EUID:-$(id -u)}" -eq 0 \
            && "${PKEXEC_UID:-}" =~ ^[0-9]+$ \
            && -n "${SCS_RESULT_FILE:-}" \
            && -f "$SCS_RESULT_FILE" ]]; then
        chown "$PKEXEC_UID" "$SCS_RESULT_FILE" 2>/dev/null || true
        chmod 600 "$SCS_RESULT_FILE" 2>/dev/null || true
    fi
    return "$codigo"
}

# Entrada declarada: ninguna (Salud) o "smart" (SMART
# completo). Cualquier otra cosa no corre ni ensucia el log.
if [[ $# -gt 1 ]]; then
    cerrar invalid_input entrada.no_declarada \
        "Esta revisión no recibe datos de entrada" \
        "Ejecutarla sin argumentos o en modo smart"
    exit $?
fi
MODO="${1:-salud}"
case "$MODO" in
    salud|discos) MODO="salud" ;;
    smart|completo) MODO="smart" ;;
    *)
        cerrar invalid_input entrada.no_declarada \
            "Modo no permitido en la revisión de discos" \
            "Usar Salud de la manada o SMART completo"
        exit $?
        ;;
esac

# SMART completo exige root ya elevado por el coordinador
# (una sola elevación para todos los discos). Aquí solo se
# verifica: jamás sudo/pkexec desde el script o la librería.
if [[ "$MODO" == "smart" ]] && ! scs_require_root; then
    scs_no_validado "SMART completo requiere elevación controlada (botón SMART completo, solo FIXER)."
    scs_evidence disk.smart_unavailable medium \
        "SMART completo sin elevación" \
        "El modo smart corre ya elevado por el coordinador; sin root no se concluye que los discos estén sanos"
    cerrar permission_denied pnx.disk_health.sin_permiso \
        "SMART completo requiere elevación controlada" \
        "Usar el botón SMART completo como FIXER" medium
    exit $?
fi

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

# --- Inventario de discos físicos ---------------------------------------------
LSBLK_BIN="${SCS_DISK_LSBLK_BIN:-lsblk}"
DISCOS=()
if scs_require_cmd "$LSBLK_BIN"; then
    LSBLK="$SCS_CMD_PATH"
    while IFS= read -r linea; do
        # shellcheck disable=SC2086
        set -- $linea
        nombre="${1:-}"; tipo="${2:-}"; tamano="${3:-}"
        if [[ "$tipo" == "disk" \
                && "$nombre" =~ ^(sd[a-z]+|nvme[0-9]+n[0-9]+|mmcblk[0-9]+)$ ]]; then
            DISCOS+=("/dev/$nombre")
            scs_info "Disco: /dev/$nombre ${tamano:+($tamano)}"
        fi
    done <<< "$("$LSBLK" -d -n -o NAME,TYPE,SIZE 2>/dev/null)"
else
    scs_no_validado "lsblk no disponible para inventariar discos"
    scs_evidence disk.inventory_unavailable medium \
        "Inventario de discos no validado" \
        "Sin lsblk no se concluye qué discos físicos hay"
    NO_VALIDADO=1
fi

# --- SMART por disco ------------------------------------------------------------
SMARTCTL_BIN="${SCS_DISK_SMARTCTL_BIN:-smartctl}"
codigo_smartctl=0
scs_require_cmd "$SMARTCTL_BIN" || codigo_smartctl=$?
if [[ "${#DISCOS[@]}" -eq 0 ]]; then
    if [[ "$NO_VALIDADO" -eq 0 ]]; then
        scs_no_validado "No se detectaron discos físicos"
        scs_evidence disk.inventory_unavailable medium \
            "Sin discos físicos detectados" \
            "El inventario no devolvió discos sd/nvme/mmc; no se concluye que el almacenamiento esté sano"
        NO_VALIDADO=1
    fi
elif [[ "$codigo_smartctl" -ne 0 ]]; then
    codigo_dep="$codigo_smartctl"
    # NO INSTALADO y SIN PERMISO no se confunden: la lección
    # de smartmontools en /usr/sbin fuera del PATH.
    if [[ "$codigo_dep" -eq 21 ]]; then
        scs_no_validado "smartmontools no instalado (smartctl ausente en PATH y /usr/sbin)"
        scs_evidence disk.smart_not_installed medium \
            "smartmontools no instalado" \
            "Sin smartctl no se puede leer SMART; no se concluye que los discos estén sanos"
        PASOS+=("Instalar smartmontools desde el repositorio oficial de Debian.")
        SIGUIENTE="Instalar smartmontools"
        if [[ "$MODO" == "smart" ]]; then
            cerrar not_installed pnx.disk_health.no_instalado \
                "smartmontools no instalado" \
                "Instalar smartmontools desde el repositorio oficial de Debian" \
                medium
            exit $?
        fi
        NO_VALIDADO=1
    else
        scs_no_validado "smartctl sin permiso de ejecución"
        scs_evidence disk.smart_unavailable medium \
            "smartctl sin permiso de ejecución" \
            "La herramienta existe pero no se puede ejecutar; no se concluye que los discos estén sanos"
        NO_VALIDADO=1
    fi
else
    SMARTCTL="$SCS_CMD_PATH"
    scs_info "SMART: herramienta detectada en $SMARTCTL"
    for dev in "${DISCOS[@]}"; do
        salida="$("$SMARTCTL" -H -A "$dev" 2>&1)"
        # Puentes USB: reintentar como SAT antes de declarar
        # sin soporte; un falso NO VALIDADO también engaña.
        if printf '%s' "$salida" | grep -qiE \
                "Unavailable|not support|Unknown USB bridge|Device does not support SMART"; then
            salida_sat="$("$SMARTCTL" -d sat -H -A "$dev" 2>&1)"
            if ! printf '%s' "$salida_sat" | grep -qiE \
                    "Unavailable|not support|Unknown USB bridge|Device does not support SMART|Read Device Identity failed"; then
                salida="$salida_sat"
            fi
        fi

        if printf '%s' "$salida" | grep -qiE \
                "Permission denied|Operation not permitted"; then
            scs_no_validado "SMART $dev requiere elevación controlada (usa SMART completo)."
            scs_evidence disk.smart_unavailable medium \
                "SMART $dev sin validar: falta elevación" \
                "Salud de la manada corre sin root; el botón SMART completo (FIXER) lo lee con una sola elevación"
            NO_VALIDADO=1
            continue
        fi
        if printf '%s' "$salida" | grep -qiE \
                "Unavailable|not support|Unknown USB bridge|Device does not support SMART"; then
            scs_no_validado "SMART $dev sin soporte en el controlador."
            scs_evidence disk.smart_unavailable medium \
                "SMART $dev sin soporte en el controlador" \
                "El puente/controlador no expone SMART; no se concluye que el disco esté sano ni dañado"
            NO_VALIDADO=1
            continue
        fi

        salud="$(printf '%s\n' "$salida" \
            | grep -iE "SMART overall-health|SMART Health Status" \
            | head -n 1 | cut -d: -f2- | tr -d ' \r')"
        if [[ -z "$salud" ]]; then
            scs_no_validado "SMART $dev: respuesta no concluyente del controlador."
            scs_evidence disk.smart_unavailable medium \
                "SMART $dev no concluyente" \
                "smartctl respondió sin dictamen de salud; no se concluye que el disco esté sano"
            NO_VALIDADO=1
            continue
        fi

        if printf '%s' "$salud" | grep -qiE "PASSED|OK"; then
            scs_ok "SMART $dev: $salud"
            scs_evidence disk.smart_ok info \
                "SMART $dev: $salud" ""
        else
            scs_warn "SMART $dev: FALLO ($salud). Respalda ya."
            scs_evidence disk.smart_health high \
                "SMART $dev reporta $salud" \
                "Dictamen del propio disco; verificar respaldo antes de seguir usando el equipo como si nada"
            registrar_hallazgo high
            PASOS+=("Respaldar los datos de $dev de inmediato y verificar el respaldo.")
            SIGUIENTE="Respaldar $dev"
        fi

        reasignados="$(printf '%s\n' "$salida" \
            | awk '/Reallocated_Sector_Ct/ {print $10}' | head -n 1)"
        pendientes="$(printf '%s\n' "$salida" \
            | awk '/Current_Pending_Sector/ {print $10}' | head -n 1)"
        [[ "$reasignados" =~ ^[0-9]+$ ]] || reasignados=0
        [[ "$pendientes" =~ ^[0-9]+$ ]] || pendientes=0
        if [[ "$reasignados" -gt 0 || "$pendientes" -gt 0 ]]; then
            if [[ "$reasignados" -ge 10 || "$pendientes" -ge 10 ]]; then
                sev_sectores="high"
            else
                sev_sectores="medium"
            fi
            scs_warn "SMART $dev: sectores dañados (reasignados: $reasignados, pendientes: $pendientes)."
            scs_evidence disk.smart_sectors "$sev_sectores" \
                "Sectores dañados en $dev" \
                "Reasignados: $reasignados, pendientes: $pendientes; un valor viejo estable no es lo mismo que uno que crece, comparar en la siguiente revisión"
            registrar_hallazgo "$sev_sectores"
            PASOS+=("Respaldar y vigilar $dev: presenta sectores físicos dañados.")
            SIGUIENTE="Respaldar y vigilar $dev"
        fi

        # NVMe: errores de integridad de datos.
        media_err="$(printf '%s\n' "$salida" \
            | awk -F: '/Media and Data Integrity Errors/ {gsub(/[ ,]/,"",$2); print $2}' \
            | head -n 1)"
        if [[ "$media_err" =~ ^[0-9]+$ && "$media_err" -gt 0 ]]; then
            scs_warn "SMART $dev: errores de integridad de datos: $media_err."
            scs_evidence disk.smart_sectors high \
                "Errores de integridad en $dev" \
                "Media and Data Integrity Errors: $media_err; respaldar y verificar antes de confiar en el disco"
            registrar_hallazgo high
            PASOS+=("Respaldar los datos de $dev y verificar el respaldo.")
            SIGUIENTE="Respaldar $dev"
        fi

        temp="$(printf '%s\n' "$salida" \
            | awk '/Temperature_Celsius|Airflow_Temperature/ {print $10}' \
            | head -n 1)"
        if [[ ! "$temp" =~ ^[0-9]+$ ]]; then
            temp="$(printf '%s\n' "$salida" \
                | awk -F: '/^Temperature:/ {gsub(/[^0-9]/,"",$2); print $2}' \
                | head -n 1)"
        fi
        if [[ "$temp" =~ ^[0-9]+$ ]]; then
            scs_info "Temperatura $dev: ${temp}°C"
            if [[ "$temp" -ge 52 ]]; then
                if [[ "$temp" -ge 60 ]]; then
                    sev_temp="high"
                else
                    sev_temp="medium"
                fi
                scs_warn "Temperatura elevada en $dev (${temp}°C)."
                scs_evidence disk.smart_temperature "$sev_temp" \
                    "Temperatura elevada en $dev: ${temp}°C" \
                    "Puede ser carga momentánea o ventilación; verificar en reposo antes de concluir daño"
                registrar_hallazgo "$sev_temp"
                PASOS+=("Revisar ventilación y temperatura de $dev en reposo.")
                SIGUIENTE="Revisar temperatura de $dev"
            fi
        fi
    done
fi

# --- Espacio e I/O: solo en Salud, SMART completo no duplica -------------------
if [[ "$MODO" == "salud" ]]; then
    DF_BIN="${SCS_DISK_DF_BIN:-df}"
    if scs_require_cmd "$DF_BIN"; then
        DF="$SCS_CMD_PATH"
        montajes_vistos=" "
        while IFS= read -r linea; do
            # df -P: fs bloques usados libres pct montaje
            # shellcheck disable=SC2086
            set -- $linea
            pct="${5:-}"; pct="${pct%\%}"
            montaje="${6:-}"
            [[ "$pct" =~ ^[0-9]+$ && -n "$montaje" ]] || continue
            case "$montajes_vistos" in
                *" $montaje "*) continue ;;
            esac
            montajes_vistos="$montajes_vistos$montaje "
            libre_kb="${4:-0}"
            [[ "$libre_kb" =~ ^[0-9]+$ ]] || libre_kb=0
            libre_mb=$((libre_kb / 1024))
            if [[ "$pct" -ge 90 ]]; then
                if [[ "$pct" -ge 95 ]]; then
                    sev_espacio="high"
                else
                    sev_espacio="medium"
                fi
                scs_warn "Partición casi llena: $montaje al ${pct}% (libre: ${libre_mb} MB)."
                scs_evidence disk.space_pressure "$sev_espacio" \
                    "Espacio crítico en $montaje: ${pct}%" \
                    "Libre aproximado: ${libre_mb} MB; verificar qué ocupa antes de borrar nada a ciegas"
                registrar_hallazgo "$sev_espacio"
                PASOS+=("Liberar espacio en $montaje tras verificar qué lo ocupa.")
                SIGUIENTE="Liberar espacio en $montaje"
            elif [[ "$pct" -ge 82 ]]; then
                scs_info "Espacio en $montaje: ${pct}% usado (libre: ${libre_mb} MB)."
                scs_evidence disk.space_pressure low \
                    "Espacio en $montaje: ${pct}%" \
                    "Recomendación opcional: limpiar temporales o caché cuando convenga"
            fi
        done <<< "$("$DF" -P -x tmpfs -x devtmpfs -x squashfs 2>/dev/null | tail -n +2)"
    else
        scs_no_validado "df no disponible para validar espacio"
        scs_evidence disk.space_unavailable medium \
            "Espacio no validado" \
            "Sin df no se concluye que las particiones tengan espacio"
        NO_VALIDADO=1
    fi

    JOURNALCTL_BIN="${SCS_DISK_JOURNALCTL_BIN:-journalctl}"
    DMESG_BIN="${SCS_DISK_DMESG_BIN:-dmesg}"
    io_salida=""
    io_codigo=1
    if scs_require_cmd "$JOURNALCTL_BIN"; then
        io_salida="$("$SCS_CMD_PATH" -k -n 200 --no-pager 2>/dev/null)"
        io_codigo=$?
    fi
    if [[ "$io_codigo" -ne 0 && -z "$io_salida" ]] \
            && scs_require_cmd "$DMESG_BIN"; then
        io_salida="$("$SCS_CMD_PATH" 2>/dev/null)"
        io_codigo=$?
    fi
    if [[ "$io_codigo" -ne 0 && -z "$io_salida" ]]; then
        scs_no_validado "Registro del kernel no disponible para errores I/O"
        scs_evidence disk.io_unavailable medium \
            "Errores I/O no validados" \
            "journalctl/dmesg no respondieron; no se concluye que no haya errores de lectura/escritura"
        NO_VALIDADO=1
    else
        io_n="$(printf '%s\n' "$io_salida" \
            | grep -ciE "I/O error|blk_update_request|Buffer I/O error" || true)"
        [[ "$io_n" =~ ^[0-9]+$ ]] || io_n=0
        if [[ "$io_n" -gt 0 ]]; then
            scs_warn "Errores de lectura/escritura (I/O) en el kernel: $io_n."
            scs_evidence disk.io_errors medium \
                "$io_n error(es) I/O recientes en el kernel" \
                "Puede ser disco, cable SATA o un medio removible; verificar qué dispositivo antes de concluir daño"
            registrar_hallazgo medium
            PASOS+=("Respaldar datos importantes y verificar disco/cable del dispositivo con errores I/O.")
            SIGUIENTE="Verificar errores I/O"
        else
            scs_ok "Sin errores de I/O recientes en el kernel."
            scs_evidence disk.io_ok info \
                "Sin errores I/O recientes" ""
        fi
    fi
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
    cerrar finding pnx.disk_health.atencion \
        "Los discos requieren revisión" \
        "$SIGUIENTE" "$SEVERIDAD"
    exit $?
fi

if [[ "$NO_VALIDADO" -eq 1 ]]; then
    cerrar not_validated pnx.disk_health.no_validado \
        "Discos no validados por completo" \
        "Completar con SMART completo como FIXER" medium
    exit $?
fi

scs_ok "Almacenamiento estable. Sin acciones pendientes."
cerrar ok pnx.disk_health.ok \
    "Discos y SMART en orden" "" info
exit $?
