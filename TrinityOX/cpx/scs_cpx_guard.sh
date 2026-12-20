#!/usr/bin/env bash
# Codename: PHD (función documentada en docs/scripts_trinityox.md)
# Name: scs_cpx_guard.sh
# Description: Contención de RED para OSINT y defensa. Baneando intentos de ataques de fuerza bruta
# Autor: CypherWolf
# BigShadow Labs
# Ruta: TrinityOX/cpx/scs_cpx_guard.sh
#
# Homologado para SCS, mismo diseño que XentinelX:
# - Sin argumento: solo ESTADO, lectura. Seguro para la terminal
#   embebida y para el botón "Activar Protocolo BSL" de Génesis.
# - Acciones que tocan red/firewall/MAC: subcomando + --confirmar
#   + root. Sin --confirmar no se ejecuta nada, sale código 2.
#   La confirmación la pide Python en la UI, no bash con read.
# - Sin GUI, sin notify-send, sin clear, sin read, sin menú.
#   El menú de CypherX serán botones en SCS, uno por modo.
#
# Uso:
#   scs_cpx_guard.sh                 estado (lectura)
#   scs_cpx_guard.sh analisis        análisis de amenazas (lectura)
#   scs_cpx_guard.sh contencion --confirmar
#   scs_cpx_guard.sh actualizacion --confirmar
#   scs_cpx_guard.sh antiscan --confirmar
#   scs_cpx_guard.sh maltego --confirmar
#   scs_cpx_guard.sh ghost --confirmar
#   scs_cpx_guard.sh intrusos --confirmar
#   scs_cpx_guard.sh mac --confirmar
#   scs_cpx_guard.sh desactivar --confirmar

SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../.." && pwd)"
LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ ! -f "$LIB" ]]; then
    echo "[!!] No se encontró la librería: $LIB" >&2
    echo "FIN: ERROR"
    exit 3
fi
# shellcheck disable=SC1090
source "$LIB"

MODO="${1:-status}"
CONFIRMAR="${2:-}"
ALERTA=0

scs_header "CypherX" "scs_cpx_guard.sh"
echo -e "        ╔══════════════════════════════════════════════════╗"
echo -e "        ║                      CypherX – Protocolo BSL. Nodo en guardia.                ║"
echo -e "        ╚══════════════════════════════════════════════════╝"
echo

detectar_interfaz() {
    ip -o -4 addr show 2>/dev/null | awk '!/127.0.0.1/ {print $2}' | head -n1
}

validar_root() {
    if [[ "$EUID" -ne 0 ]]; then
        scs_error "Este modo debe ejecutarse como root."
        scs_fin_error
        exit 1
    fi
}

exigir_confirmacion() {
    if [[ "$CONFIRMAR" != "--confirmar" ]]; then
        scs_warn "Modo '$MODO' toca la red/firewall. No se ejecutó nada."
        echo "      Se requiere confirmación en SCS (--confirmar) y root."
        echo "FIN: ERROR"
        exit 2
    fi
    validar_root
}

estado() {
    local nodo iface
    nodo="$(hostname)"
    iface="$(detectar_interfaz)"

    echo "      Validando estructura de archivos estratégicos..."
    for f in "$BLACKLIST" "$ALLOWLIST"; do
        if [[ -f "$f" ]]; then
            echo "      Archivo táctico listo: $f"
        else
            scs_warn "Falta archivo táctico: $f (se crea en un modo con root)"
            ALERTA=1
        fi
    done

    echo "      Nodo detectado: $nodo"
    if [[ -n "$iface" ]]; then
        echo "      Interfaz activa: $iface"
    else
        scs_warn "Sin conexión de red."
        ALERTA=1
    fi

    if ping -c1 -W2 8.8.8.8 &>/dev/null; then
        echo "      Red operativa."
    else
        scs_warn "Conexión caída o sin salida a internet."
        ALERTA=1
    fi

    if ss -tln 2>/dev/null | grep -q ":${TOR_PORT} "; then
        echo "      TOR activo en ${TOR_PORT}."
    else
        scs_warn "TOR no responde en ${TOR_PORT}."
        ALERTA=1
    fi

    if pgrep -x privoxy >/dev/null 2>&1; then
        echo "      Privoxy activo."
    else
        scs_warn "Privoxy inactivo."
        ALERTA=1
    fi

    if [[ -f /etc/proxychains.conf ]] && grep -q "socks5 127.0.0.1 ${TOR_PORT}" /etc/proxychains.conf; then
        echo "      Proxychains configurado."
    else
        scs_warn "Proxychains mal configurado o no instalado."
        ALERTA=1
    fi

    if iptables -L OUTPUT -n >/dev/null 2>&1; then
        if iptables -L OUTPUT -n 2>/dev/null | grep -q "DROP"; then
            echo "      Protección activa [modo CypherX]."
        else
            scs_warn "Red activa sin contención."
            ALERTA=1
        fi
    else
        echo "      Estado de firewall: sin privilegios para leer iptables."
    fi

    echo
    if [[ "$ALERTA" -eq 0 ]]; then
        scs_ok "CypherX en guardia. Sin alertas."
    else
        scs_warn "CypherX en guardia, con alertas arriba."
    fi
    scs_fin_ok
    exit 0
}

analisis() {
    echo "      Analizando amenazas activas..."
    echo
    echo "      Puertos en escucha:"
    ss -tuln state listening 2>/dev/null | awk 'NR>1 {print "      ", $1, $4}' | sort -u
    echo
    echo "      Conexiones establecidas:"
    ss -tun state established 2>/dev/null | awk 'NR>1 {print "      ", $4, "->", $5}' | sort -u
    echo
    echo "      Ruta por defecto:"
    ip route 2>/dev/null | awk '/^default/ {print "      ", $0}'
    echo
    echo "      Vecinos en la red:"
    ip neigh 2>/dev/null | awk '{print "      ", $1, $5, $6}'
    echo
    scs_ok "Análisis de amenazas ejecutado."
    scs_fin_ok
    exit 0
}

# --- Acciones: solo con root + --confirmar, reglas originales ---

aplicar_contencion() {
    exigir_confirmacion
    echo "      Activando contención total..."
    iptables -F
    iptables -P INPUT DROP
    iptables -P FORWARD DROP
    iptables -P OUTPUT DROP
    iptables -A INPUT -i lo -j ACCEPT
    iptables -A OUTPUT -o lo -j ACCEPT
    iptables -A OUTPUT -p tcp --dport "$TOR_PORT" -j ACCEPT
    iptables -A OUTPUT -p tcp --dport "$DNS_PORT" -j ACCEPT
    scs_ok "Contención total activada."
    scs_fin_ok
}

modo_actualizacion() {
    exigir_confirmacion
    echo "      Activando modo actualización..."
    iptables -F
    iptables -P INPUT DROP
    iptables -P FORWARD DROP
    iptables -P OUTPUT DROP
    iptables -A INPUT -i lo -j ACCEPT
    iptables -A OUTPUT -o lo -j ACCEPT
    iptables -A OUTPUT -p tcp --dport 53 -j ACCEPT
    iptables -A OUTPUT -p tcp --dport 80 -j ACCEPT
    iptables -A OUTPUT -p tcp --dport 443 -j ACCEPT
    scs_ok "Modo actualización activado."
    scs_fin_ok
}

activar_antiscan() {
    exigir_confirmacion
    echo "      [SYS_LOG] >> 01000011 01111001 01110000 01101000 01100101 01110010 00101101 01011000"
    iptables -N BAD_PING 2>/dev/null
    iptables -F BAD_PING
    iptables -A INPUT -p icmp --icmp-type echo-request -m recent --name badping --set
    iptables -A INPUT -p icmp --icmp-type echo-request -m recent --name badping --update --seconds 60 --hitcount 2 -j DROP
    iptables -N PORTSCAN 2>/dev/null
    iptables -F PORTSCAN
    iptables -A PORTSCAN -p tcp --syn -m recent --name portscan --set
    iptables -A PORTSCAN -p tcp --syn -m recent --name portscan --update --seconds 60 --hitcount 2 -j DROP
    iptables -A INPUT -p tcp --syn -j PORTSCAN
    scs_ok "Modo Sombra activado. Antiscan en guardia."
    scs_fin_ok
}

modo_maltego() {
    exigir_confirmacion
    echo "      Activando Operación Maltego..."
    iptables -F
    iptables -P INPUT DROP
    iptables -P FORWARD DROP
    iptables -P OUTPUT DROP
    iptables -A INPUT -i lo -j ACCEPT
    iptables -A OUTPUT -o lo -j ACCEPT
    iptables -A OUTPUT -p tcp --dport 53 -j ACCEPT
    iptables -A OUTPUT -p udp --dport 53 -j ACCEPT
    iptables -A OUTPUT -p tcp --dport 443 -j ACCEPT
    iptables -A OUTPUT -p tcp --dport 80 -j ACCEPT
    iptables -A OUTPUT -p tcp --dport 9050 -j ACCEPT
    scs_ok "Reglas aplicadas. Maltego puede operar."
    scs_fin_ok
}

modo_ghost() {
    exigir_confirmacion
    echo "      Activando navegación Ghost con proxychains..."
    iptables -F
    iptables -P INPUT DROP
    iptables -P FORWARD DROP
    iptables -P OUTPUT DROP
    iptables -A INPUT -i lo -j ACCEPT
    iptables -A OUTPUT -o lo -j ACCEPT
    iptables -A OUTPUT -p tcp --dport "$DNS_PORT" -j ACCEPT
    iptables -A OUTPUT -p tcp --dport "$TOR_PORT" -j ACCEPT
    iptables -A OUTPUT -p tcp --dport "$PRIVOXY_PORT" -j ACCEPT
    iptables -A OUTPUT -p tcp --dport 80 -j ACCEPT
    iptables -A OUTPUT -p tcp --dport 443 -j ACCEPT
    # Sin abrir Firefox desde SCS: la navegación la abre el usuario.
    echo "      Ejecuta tus comandos con: proxychains <comando>"
    scs_ok "Modo navegación Ghost activado."
    scs_fin_ok
}

detectar_y_banear() {
    exigir_confirmacion
    echo "      Buscando conexiones sospechosas..."
    local conexiones ip encontrada=0
    conexiones=$(ss -tun state established 2>/dev/null | awk 'NR>1 {print $5}' | sed 's/:[0-9]*$//; s/^\[//; s/\]$//' | sort -u)
    for ip in $conexiones; do
        if [[ -f "$BLACKLIST" ]] && grep -qxF "$ip" "$BLACKLIST"; then
            scs_warn "IP maliciosa detectada: $ip"
            iptables -A INPUT -s "$ip" -j DROP
            encontrada=1
        fi
    done
    if [[ "$encontrada" -eq 1 ]]; then
        scs_warn "Amenaza baneada en INPUT. Red NO desconectada automáticamente."
    else
        scs_ok "Sin IPs de la blacklist conectadas."
    fi
    scs_fin_ok
}

spoof_mac() {
    exigir_confirmacion
    local iface
    iface="$(detectar_interfaz)"
    if [[ -z "$iface" ]]; then
        scs_error "Sin interfaz activa para cambiar MAC."
        scs_fin_error
        exit 1
    fi
    echo "      Aplicando cambio de MAC en $iface..."
    ip link set "$iface" down
    macchanger -r "$iface"
    ip link set "$iface" up
    macchanger -s "$iface" | grep "Current"
    scs_ok "MAC cambiada en $iface."
    scs_fin_ok
}

desactivar_todo() {
    exigir_confirmacion
    echo "      Desactivando todas las reglas de seguridad..."
    iptables -F
    iptables -P INPUT ACCEPT
    iptables -P FORWARD ACCEPT
    iptables -P OUTPUT ACCEPT
    scs_warn "Protección desactivada. Restauración del sistema realizada."
    scs_fin_ok
}

case "$MODO" in
    status|estado)        estado ;;
    analyze|analisis)      analisis ;;
    lockdown|contencion)    aplicar_contencion ;;
    patch|actualizacion) modo_actualizacion ;;
    blackout|antiscan)      activar_antiscan ;;
    maltego)       modo_maltego ;;
    ghost)         modo_ghost ;;
    hunt|intrusos)      detectar_y_banear ;;
    mask|mac)           spoof_mac ;;
    stand_down|desactivar)    desactivar_todo ;;
    *)
        scs_warn "Modo no permitido: $MODO"
        echo "      Modos: status, analyze, lockdown, patch,"
        echo "             blackout, maltego, ghost, hunt, mask, stand_down"
        echo "FIN: ERROR"
        exit 2
        ;;
esac
