#!/usr/bin/env bash
# TRINITY-SCRIPTS-V1 Codename: ROOTWATCH. Salida comun SCS, sin emoji en app.
# ============================================================
#  Archivo:     scs_cpx_persistence_watch.sh
#  Descripción: auditoría rápida de mecanismos de persistencia
#               (cron, systemd user, autostart y shells) sin root.
#  Autor:       CypherWolf / BigShadow Labs
#  Ruta:        SCS/TrinityOX/cpx/scs_cpx_persistence_watch.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#  Salida: 0 ok, 1 error, 2 hallazgo sospechoso, 3 falta lib.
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
    AMARILLO=""; YELLOW=""; MORA=""; MORA2=""; MAGENTA=""; CPX=""
fi

log_info() { [[ "$MODO_APP" == "1" ]] && echo "[..] $1" || echo -e "      $1"; }
log_ok()   { [[ "$MODO_APP" == "1" ]] && echo "[OK] $1" || scs_ok "$1"; }
log_warn() { ALERTA=1; [[ "$MODO_APP" == "1" ]] && echo "[!!] $1" || scs_warn "$1"; }

if [[ "$MODO_APP" == "1" ]]; then
    echo "=== CypherX | Vigilancia de Persistencia ==="
else
    scs_header "CypherX" "scs_cpx_persistence_watch.sh"
    echo -e "$ROJO2        ╔══════════════════════════════════════════════════╗$NC"
    echo -e "$ROJO2        ║    CypherX – Auditoría de Persistencia       ║$NC"
    echo -e "$ROJO2        ╚══════════════════════════════════════════════════╝$NC"
    echo
fi

# 1. Crontab del usuario
CRON_USER=$(crontab -l 2>/dev/null | grep -vE '^\s*#|^\s*$' || true)
if [[ -n "$CRON_USER" ]]; then
    log_warn "Tareas programadas activas en crontab del usuario:"
    echo "$CRON_USER" | while IFS= read -r l; do log_info "CRON: $l"; done
else
    log_ok "Crontab del usuario vacío (sin tareas ocultas)."
fi

# 2. Servicios systemd a nivel de usuario (~/.config/systemd/user)
USER_UNITS_DIR="$HOME/.config/systemd/user"
if [[ -d "$USER_UNITS_DIR" ]]; then
    UNITS=$(find "$USER_UNITS_DIR" -maxdepth 2 -name "*.service" 2>/dev/null || true)
    if [[ -n "$UNITS" ]]; then
        log_warn "Servicios systemd personalizados encontrados en perfil de usuario:"
        echo "$UNITS" | while IFS= read -r u; do log_info "UNIT: $u"; done
    else
        log_ok "Sin servicios systemd ocultos en perfil de usuario."
    fi
else
    log_ok "Sin directorio systemd/user personalizado."
fi

# 3. Entradas gráficas de autoarranque (~/.config/autostart)
AUTOSTART_DIR="$HOME/.config/autostart"
if [[ -d "$AUTOSTART_DIR" ]]; then
    DESKTOP_FILES=$(find "$AUTOSTART_DIR" -maxdepth 1 -name "*.desktop" 2>/dev/null || true)
    if [[ -n "$DESKTOP_FILES" ]]; then
        log_info "Entradas en autostart gráfico detectadas:"
        for df in $DESKTOP_FILES; do
            EXEC_LINE=$(grep -E '^Exec=' "$df" 2>/dev/null | head -n 1 || echo "sin Exec")
            log_info "$(basename "$df") -> $EXEC_LINE"
            if echo "$EXEC_LINE" | grep -qiE "(curl|wget|bash -c|sh -c|nc |python.*-c|/tmp/|/dev/shm/)"; then
                log_warn "Comando sospechoso en autostart: $(basename "$df")"
            fi
        done
    else
        log_ok "Sin entradas de autoarranque gráfico en ~/.config/autostart."
    fi
fi

# 4. Modificaciones recientes (<48h) o comandos peligrosos en archivos de shell
for rc in "$HOME/.bashrc" "$HOME/.zshrc" "$HOME/.profile"; do
    [[ -f "$rc" ]] || continue
    if find "$rc" -mtime -2 2>/dev/null | grep -q .; then
        log_info "Archivo de inicio modificado en las últimas 48h: $(basename "$rc")"
    fi
    if grep -qiE "(curl.*\|.*sh|wget.*\|.*sh|/dev/tcp/|base64 -d|nc -e)" "$rc" 2>/dev/null; then
        log_warn "Patrón sospechoso detectado dentro de $(basename "$rc")."
    fi
done

echo "FIN: OK"
exit $([[ "$ALERTA" -eq 1 ]] && echo 2 || echo 0)
