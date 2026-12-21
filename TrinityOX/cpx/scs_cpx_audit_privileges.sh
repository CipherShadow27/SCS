#!/usr/bin/env bash
# TRINITY-SCRIPTS-V1 Codename: KEYHOLDER. Salida comun SCS, sin emoji en app.
# ============================================================
#  Archivo:     scs_cpx_audit_privileges.sh
#  Descripción: auditoría de privilegios, grupos críticos,
#               cuentas UID 0 y binarios SUID en rutas locales
#               para la guardia nocturna de CypherX.
#  Autor:       CypherWolf / BigShadow Labs
#  Ruta:        SCS/TrinityOX/cpx/scs_cpx_audit_privileges.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#             Solo lectura (sin root). Soporta SCS_APP=1.
#  Salida: 0 ok, 1 error, 2 alerta de privilegios, 3 falta lib.
# ============================================================

LIB="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)/core/lib/scs_lib.sh"
if [[ ! -r "$LIB" ]]; then
    echo "[!!] No se encontró la librería: $LIB" >&2
    echo "FIN: ERROR" >&2
    exit 3
fi
# shellcheck disable=SC1090
source "$LIB"

MODO_APP="${SCS_APP:-0}"
ALERTA=0

if [[ "$MODO_APP" == "1" ]]; then
    NC=""; VERDE=""; GREEN=""; ROJO=""; ROJO2=""; RED=""
    AMARILLO=""; YELLOW=""; MORA=""; MORA2=""; MAGENTA=""
    PNX=""; XNX=""; CPX=""
fi

log_info() { [[ "$MODO_APP" == "1" ]] && echo "[..] $1" || echo -e "      $1"; }
log_ok()   { [[ "$MODO_APP" == "1" ]] && echo "[OK] $1" || scs_ok "$1"; }
log_warn() { ALERTA=1; [[ "$MODO_APP" == "1" ]] && echo "[!!] $1" || scs_warn "$1"; }

if [[ "$MODO_APP" == "1" ]]; then
    echo "=== CypherX | Auditoría de Privilegios y Escalada ==="
else
    scs_header "CypherX" "scs_cpx_audit_privileges.sh"
    echo -e "$ROJO2        ╔══════════════════════════════════════════════════╗$NC"
    echo -e "$ROJO2        ║      CypherX – Auditoría de Privilegios         ║$NC"
    echo -e "$ROJO2        ╚══════════════════════════════════════════════════╝$NC"
    echo
fi

auditar_privilegios() {
    local usuario_actual
    usuario_actual=$(whoami)
    log_info "Usuario actual ejecutando sesión: $usuario_actual"

    # 1. Revisar cuentas con UID 0 en /etc/passwd (solo root debe tener UID 0)
    local uids_cero
    uids_cero=$(awk -F: '$3 == 0 {print $1}' /etc/passwd 2>/dev/null | paste -sd "," - || echo "")
    if [[ "$uids_cero" == "root" ]]; then
        log_ok "Integridad UID 0: únicamente 'root' posee privilegios de superusuario."
    elif [[ -n "$uids_cero" ]]; then
        log_warn "ALERTA CRÍTICA: Múltiples cuentas con UID 0 detectadas: $uids_cero"
    fi

    # 2. Listar cuentas con shell interactiva válida
    local cuentas_shell
    cuentas_shell=$(awk -F: '$7 ~ /(bash|zsh|sh|fish)$/ && $7 !~ /nologin|false/ {print $1 "(" $3 ")"}' /etc/passwd 2>/dev/null | paste -sd ", " - || echo "")
    log_info "Cuentas con consola interactiva: ${cuentas_shell:-ninguna}"

    # 3. Auditar pertenencia a grupos de alto privilegio (sudo, adm, disk, docker, wheel)
    local grupos_criticos=("sudo" "wheel" "adm" "disk" "docker" "lxd")
    for grp in "${grupos_criticos[@]}"; do
        local miembros
        miembros=$(getent group "$grp" 2>/dev/null | awk -F: '{print $4}')
        if [[ -n "$miembros" ]]; then
            if [[ "$grp" == "disk" || "$grp" == "docker" || "$grp" == "lxd" ]]; then
                log_warn "Grupo de acceso directo a hardware/root '$grp' tiene miembros: $miembros"
            else
                log_info "Grupo administrativo '$grp': $miembros"
            fi
        fi
    done

    # 4. Verificar permisos de archivos sensibles del sistema
    local perm_passwd perm_shadow
    perm_passwd=$(stat -c "%a" /etc/passwd 2>/dev/null || echo "000")
    perm_shadow=$(stat -c "%a" /etc/shadow 2>/dev/null || echo "000")

    if [[ "$perm_passwd" != "644" ]]; then
        log_warn "Permisos anómalos en /etc/passwd ($perm_passwd, esperado 644)."
    else
        log_ok "Permisos /etc/passwd correctos (644)."
    fi

    if [[ "$perm_shadow" != "640" && "$perm_shadow" != "600" && "$perm_shadow" != "000" ]]; then
        log_warn "Permisos inseguros en /etc/shadow ($perm_shadow)."
    else
        log_ok "Permisos /etc/shadow protegidos ($perm_shadow)."
    fi

    # 5. Buscar binarios SUID/SGID sospechosos en rutas de usuario y temporales (< 0.1s)
    log_info "Escaneando binarios SUID en rutas locales (/home, /tmp, /var/tmp, /usr/local)..."
    local suid_locales
    suid_locales=$(find "$HOME" /tmp /var/tmp /usr/local/bin -xdev \( -perm -4000 -o -perm -2000 \) -type f 2>/dev/null | paste -sd ", " - || true)

    if [[ -n "$suid_locales" ]]; then
        log_warn "Binarios con bit SUID/SGID hallados en rutas no estándar: $suid_locales"
    else
        log_ok "Sin binarios SUID/SGID sospechosos en rutas de usuario o temporales."
    fi

    # 6. Verificar reglas NOPASSWD visibles en /etc/sudoers.d (si son legibles)
    local nopass_hits
    nopass_hits=$(grep -rn "NOPASSWD" /etc/sudoers.d/ 2>/dev/null | grep -v "^#" || true)
    if [[ -n "$nopass_hits" ]]; then
        log_warn "Reglas NOPASSWD detectadas en /etc/sudoers.d/ (revisar necesidad)."
    fi
}

auditar_privilegios

echo "FIN: OK"
exit $([[ "$ALERTA" -eq 1 ]] && echo 2 || echo 0)
