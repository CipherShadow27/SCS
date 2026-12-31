#!/usr/bin/env bash
# TRINITY-SCRIPTS-V1 Codename: SCOPEWARD. Salida comun SCS, sin emoji en app.
# ============================================================
#  Archivo:     scs_cpx_scope_guard.sh
#  Descripción: validador ético y de alcance (Scope Guard).
#               Bloquea acciones activas sobre IPs ajenas y
#               educa sobre perímetros autorizados.
#  Autor:       CypherWolf / BigShadow Labs
#  Ruta:        SCS/TrinityOX/cpx/scs_cpx_scope_guard.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#  Salida: 0 autorizado (red local/whitelist), 1 error, 2 fuera de alcance.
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
OBJETIVO="${1:-}"
WHITELIST_FILE="$HOME/.config/scs/authorized_targets.txt"

if [[ "$MODO_APP" == "1" ]]; then
    NC=""; VERDE=""; GREEN=""; ROJO=""; ROJO2=""; RED=""
    AMARILLO=""; YELLOW=""; CPX=""
fi

log_info() { [[ "$MODO_APP" == "1" ]] && echo "[..] $1" || echo -e "      $1"; }
log_ok()   { [[ "$MODO_APP" == "1" ]] && echo "[OK] $1" || scs_ok "$1"; }
log_warn() { [[ "$MODO_APP" == "1" ]] && echo "[!!] $1" || scs_warn "$1"; }

if [[ "$MODO_APP" == "1" ]]; then
    echo "=== CypherX | Control Ético y Alcance (Scope Guard) ==="
else
    scs_header "CypherX" "scs_cpx_scope_guard.sh"
    echo -e "$ROJO2        ╔══════════════════════════════════════════════════╗$NC"
    echo -e "$ROJO2        ║      CypherX – Guardián de Alcance Ético     ║$NC"
    echo -e "$ROJO2        ╚══════════════════════════════════════════════════╝$NC"
    echo
fi

if [[ -z "$OBJETIVO" ]]; then
    log_info "Uso: $0 <IP_O_DOMINIO>"
    echo "FIN: ERROR"
    exit 1
fi

# Limpiar esquema http/https o puertos si vienen pegados
OBJ_LIMPIO=$(echo "$OBJETIVO" | sed -E 's|^https?://||' | cut -d'/' -f1 | cut -d':' -f1)

# 1. Verificar si es Loopback o Red Privada Local (RFC 1918)
if [[ "$OBJ_LIMPIO" =~ ^(localhost|127\.|10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[0-1])\.|::1|fe80:) ]]; then
    log_ok "ALCANCE AUTORIZADO: $OBJ_LIMPIO pertenece a tu entorno local o laboratorio privado."
    echo "FIN: OK"
    exit 0
fi

# 2. Verificar si está en la lista blanca explícita de laboratorio del usuario
true # alcance: lectura, no crea directorios
if [[ -f "$WHITELIST_FILE" ]] && grep -qx "$OBJ_LIMPIO" "$WHITELIST_FILE"; then
    log_ok "ALCANCE AUTORIZADO: $OBJ_LIMPIO figura en tu lista blanca de laboratorio ($WHITELIST_FILE)."
    echo "FIN: OK"
    exit 0
fi

# 3. Objetivo externo no autorizado -> Bloquear acción ofensiva y educar
log_warn "ACCIÓN BLOQUEADA POR POLÍTICA ÉTICA: '$OBJ_LIMPIO' es una dirección externa no autorizada."
log_info "Explicación: Escanear puertos, lanzar pruebas de fuerza bruta o auditar activamente infraestructura de terceros sin autorización escrita es ilegal y expone tu red."
log_info "Alternativa segura: Usa únicamente consultas OSINT pasivas (ipinfo o audit_url) o añade tu propio servidor de pruebas a $WHITELIST_FILE."

echo "FIN: OK"
exit 2
