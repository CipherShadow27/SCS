#!/usr/bin/env bash
# ============================================================
#  Archivo:     scs_pnx_cyber_hygiene.sh  [HYGIENE-PNX-V1]
#  Descripción: PrimeNodeX audita actualizaciones pendientes,
#               bloqueador en Firefox y gestor de contraseñas.
#               Solo lectura, sin root y sin red: el conteo de
#               paquetes sale de la caché local de APT, nunca
#               de un apt update lanzado desde aquí.
#  Ruta:        TrinityOX/pnx/bio_chassis/scs_pnx_cyber_hygiene.sh
#  Contrato:    scs_lib 2.0.1 · scs.result/1 · pnx.cyber_hygiene
#  Entrada:     ninguna. Root: no. Red: no.
#  Escritura:   solo el resultado interno logs/resultados/
#               pnx.cyber_hygiene.json dentro de SCS.
#  Salida:      ok 0 · finding 10 · not_validated 20
#               not_installed 21 · permission_denied 22
#               invalid_input 23 · error 1
#  Regla SCS:   solo terminal embebida, sin notify/GUI/clear/read.
#               Las recomendaciones opcionales (uBlock/KeePass)
#               no son hallazgo: pueden ser falso positivo si
#               usas otro navegador, perfil o gestor.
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
export SCS_ACTION_ID="pnx.cyber_hygiene"
if [[ "${SCS_APP:-0}" == "1" && -z "${SCS_RESULT_FILE:-}" ]]; then
    export SCS_RESULT_FILE="$SCS_ROOT/logs/resultados/pnx.cyber_hygiene.json"
    mkdir -p -- "$(dirname -- "$SCS_RESULT_FILE")" 2>/dev/null || true
fi
# shellcheck disable=SC1090
source "$LIB"

scs_init pnx pnx.cyber_hygiene "Higiene digital y parches" || exit $?
scs_install_traps
scs_header

if [[ $# -ne 0 ]]; then
    scs_finish invalid_input entrada.no_declarada \
        "Esta revisión no recibe datos de entrada" \
        "Ejecutarla sin argumentos"
    exit $?
fi

UMBRAL_GENERALES=15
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

# --- Actualizaciones según la caché local de APT ------------------------------
# Una sola llamada (antes eran dos apt list seguidos). Sin apt update:
# eso es red + root y no le toca a una revisión de solo lectura; por eso
# el conteo puede ir atrasado si la caché es vieja y el plan lo advierte.
APT_BIN="${SCS_HYGIENE_APT_BIN:-apt}"
if scs_require_cmd "$APT_BIN"; then
    APT="$SCS_CMD_PATH"
    lista="$("$APT" list --upgradable 2>/dev/null)"
    codigo_apt=$?
    if [[ "$codigo_apt" -ne 0 ]]; then
        scs_no_validado "APT no devolvió la lista de actualizaciones"
        scs_evidence hygiene.apt_unavailable medium \
            "No se pudieron leer las actualizaciones pendientes" \
            "apt list --upgradable salió con código $codigo_apt"
        NO_VALIDADO=1
    else
        pendientes="$(printf '%s\n' "$lista" \
            | grep -vc '^Listing' || true)"
        # grep -c sobre lista vacía cuenta la línea vacía: corregir.
        if [[ -z "$(printf '%s' "$lista" | tr -d '[:space:]')" ]]; then
            pendientes=0
        fi
        seguridad="$(printf '%s\n' "$lista" \
            | grep -ciE '(-security/|/[^ ]*-security)' || true)"
        [[ "$pendientes" =~ ^[0-9]+$ ]] || pendientes=0
        [[ "$seguridad" =~ ^[0-9]+$ ]] || seguridad=0

        if [[ "$seguridad" -gt 0 ]]; then
            scs_warn "Hay $seguridad actualizaciones de SEGURIDAD pendientes (total: $pendientes paquetes, según la caché local de APT)."
            scs_evidence hygiene.security_updates medium \
                "$seguridad actualizaciones de seguridad pendientes" \
                "Total pendiente: $pendientes paquetes según la caché local de APT; puede ir atrasada si no se actualiza la caché"
            registrar_hallazgo
            PASOS+=("Aplicar los parches de seguridad con confirmación manual y respaldo previo; no automatizar la actualización desde SCS.")
            SIGUIENTE="Aplicar los parches de seguridad con confirmación"
        elif [[ "$pendientes" -gt "$UMBRAL_GENERALES" ]]; then
            scs_warn "Hay $pendientes actualizaciones generales disponibles (según la caché local de APT)."
            scs_evidence hygiene.updates_available medium \
                "$pendientes actualizaciones generales pendientes" \
                "Umbral de atención: más de $UMBRAL_GENERALES; conteo según la caché local de APT"
            registrar_hallazgo
            PASOS+=("Actualizar paquetes en un momento libre, con confirmación manual y respaldo previo.")
            SIGUIENTE="Actualizar paquetes en un momento libre"
        else
            scs_ok "Sistema al día según la caché local de APT ($pendientes paquetes pendientes, 0 de seguridad)."
            scs_evidence hygiene.updates info \
                "Actualizaciones pendientes: $pendientes" \
                "Ninguna de seguridad según la caché local de APT"
        fi
    fi
else
    codigo_dep=$?
    if [[ "$codigo_dep" -eq 22 ]]; then
        scs_no_validado "APT existe sin permiso de ejecución"
        scs_evidence hygiene.apt_unavailable medium \
            "Sin permiso para leer las actualizaciones" \
            "apt existe pero no es ejecutable"
        SIN_PERMISO=1
    else
        scs_no_validado "APT no disponible en este entorno"
        scs_evidence hygiene.apt_unavailable medium \
            "No se pudieron leer las actualizaciones pendientes" \
            "Falta apt; no se concluye que el sistema esté al día"
        NO_VALIDADO=1
    fi
fi

# --- Bloqueador de rastreadores en Firefox -------------------------------------
# Recomendación opcional, no hallazgo: la extensión puede vivir en otro
# perfil/navegador o con otro nombre y no verla no prueba que falte.
FF_DIR="${SCS_HYGIENE_FIREFOX_DIR:-$HOME/.mozilla/firefox}"
if [[ -d "$FF_DIR" ]]; then
    ublock="$(find "$FF_DIR" -maxdepth 4 \
        \( -iname '*ublock*' \
           -o -iname 'uBlock0@raymondhill.net*' \) \
        -print -quit 2>/dev/null || true)"
    if [[ -n "$ublock" ]]; then
        scs_ok "Firefox con bloqueador de rastreadores/anuncios visible en el perfil."
        scs_evidence hygiene.browser_blocker info \
            "Bloqueador visible en el perfil de Firefox" ""
    else
        scs_info "Recomendación opcional: no se vio uBlock Origin en el perfil de Firefox; puede estar en otro perfil o navegador."
        scs_evidence hygiene.browser_blocker_unconfirmed low \
            "Bloqueador no confirmado en Firefox" \
            "Recomendación opcional: valorar uBlock Origin; puede ser falso positivo si usas otro perfil o navegador"
    fi
else
    scs_info "Sin perfil de Firefox que revisar; puede usarse otro navegador."
    scs_evidence hygiene.browser_not_detected info \
        "Sin perfil de Firefox detectado" \
        "No se concluye nada sobre el navegador en uso"
fi

# --- Gestor de contraseñas ------------------------------------------------------
# Recomendación opcional, no hallazgo: puede haber otro gestor (navegador,
# móvil, otro programa) que esta revisión no ve.
KEEPASS_BIN="${SCS_HYGIENE_KEEPASSXC_BIN:-keepassxc}"
if scs_require_cmd "$KEEPASS_BIN"; then
    scs_ok "Gestor de contraseñas cifrado disponible (KeePassXC)."
    scs_evidence hygiene.password_manager info \
        "KeePassXC disponible" ""
else
    scs_info "Recomendación opcional: sin KeePassXC visible; puede usarse otro gestor de contraseñas."
    scs_evidence hygiene.password_manager_unconfirmed low \
        "Gestor de contraseñas no confirmado" \
        "Recomendación opcional: valorar KeePassXC local; puede ser falso positivo si usas otro gestor"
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
    scs_finish finding pnx.cyber_hygiene.atencion \
        "La higiene digital requiere revisión" "$SIGUIENTE" "$SEVERIDAD"
    exit $?
fi

if [[ "$SIN_PERMISO" -eq 1 ]]; then
    scs_finish permission_denied pnx.cyber_hygiene.sin_permiso \
        "No se pudo validar la higiene por permiso" \
        "Revisar el permiso de apt" medium
    exit $?
fi

if [[ "$NO_VALIDADO" -eq 1 ]]; then
    scs_finish not_validated pnx.cyber_hygiene.no_validado \
        "Higiene no validada por completo" \
        "Repetir la revisión cuando APT responda" medium
    exit $?
fi

scs_ok "Higiene digital en orden. Sin acciones pendientes."
scs_finish ok pnx.cyber_hygiene.ok "Higiene digital en orden" "" info
exit $?
