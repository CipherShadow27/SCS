#!/usr/bin/env bash
# TRINITY-SCRIPTS-V1 Codename: DNSWATCH. Salida comun SCS, sin emoji en app.
# ============================================================
#  Archivo:     scs_xnx_dns_leak.sh
#  Descripción: audita fugas de DNS cuando hay VPN/Tor activo y
#               busca archivos con secretos expuestos en $HOME.
#  Autor:       CypherWolf / BigShadow Labs
#  Ruta:        SCS/TrinityOX/xnx/scs_xnx_dns_leak.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#  Salida: 0 ok, 1 error, 2 fuga o secreto expuesto, 3 falta lib.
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
    AMARILLO=""; YELLOW=""; MORA=""; MORA2=""; MAGENTA=""; XNX=""
fi

log_info() { [[ "$MODO_APP" == "1" ]] && echo "[..] $1" || echo -e "      $1"; }
log_ok()   { [[ "$MODO_APP" == "1" ]] && echo "[OK] $1" || scs_ok "$1"; }
log_warn() { ALERTA=1; [[ "$MODO_APP" == "1" ]] && echo "[!!] $1" || scs_warn "$1"; }

if [[ "$MODO_APP" == "1" ]]; then
    echo "=== XentinelX | Fugas DNS y Secretos Locales ==="
else
    scs_header "XentinelX" "scs_xnx_dns_leak.sh"
    echo -e "$MORA2        ╔══════════════════════════════════════════════════╗$NC"
    echo -e "$MORA2        ║     XentinelX – Fugas DNS y Secretos Locales    ║$NC"
    echo -e "$MORA2        ╚══════════════════════════════════════════════════╝$NC"
    echo
fi

# 1. Verificar coherencia de DNS frente a interfaces VPN activas
VPN_IFACE=$(ip -o link show 2>/dev/null | awk -F': ' '{print $2}' | grep -E '^(tun|wg|proton|mullvad)[0-9a-zA-Z_-]*' | head -n 1 || true)
DNS_LIST=$(grep -E '^nameserver' /etc/resolv.conf 2>/dev/null | awk '{print $2}' | paste -sd ", " - || echo "ninguno")

log_info "Servidores DNS configurados: $DNS_LIST"

if [[ -n "$VPN_IFACE" ]]; then
    log_info "Interfaz VPN detectada: $VPN_IFACE"
    if echo "$DNS_LIST" | grep -qE "192\.168\.|10\.0\.0\.1"; then
        log_warn "POSIBLE FUGA DNS: Tienes VPN activa ($VPN_IFACE) pero el DNS sigue apuntando a tu router local ($DNS_LIST)."
    else
        log_ok "DNS enrutado fuera del router local durante sesión VPN."
    fi
else
    log_info "Sin interfaz VPN activa en este momento."
fi

# 2. Buscar archivos de claves o secretos en carpetas comunes con permisos laxos
log_info "Revisando permisos de llaves y archivos sensibles en perfil de usuario..."
for ruta_check in "$HOME" "$HOME/Escritorio" "$HOME/Desktop" "$HOME/Descargas" "$HOME/Downloads" "$HOME/Documentos"; do
    [[ -d "$ruta_check" ]] || continue
    while IFS= read -r archivo; do
        [[ -f "$archivo" ]] || continue
        perms=$(stat -c "%a" "$archivo" 2>/dev/null || echo "600")
        # Si el último dígito no es 0 (otros usuarios pueden leerlo)
        if [[ "${perms: -1}" != "0" ]]; then
            log_warn "Archivo sensible legible por otros usuarios ($perms): $archivo (usa chmod 600)."
        fi
    done < <(find "$ruta_check" -maxdepth 1 \( -name ".env" -o -name "id_rsa" -o -name "*.pem" -o -iname "*password*" -o -iname "*clave*" \) 2>/dev/null)
done

[[ "$ALERTA" -eq 0 ]] && log_ok "Sin fugas DNS evidentes ni archivos secretos mal protegidos."

echo "FIN: OK"
exit $([[ "$ALERTA" -eq 1 ]] && echo 2 || echo 0)
