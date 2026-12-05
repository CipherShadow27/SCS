#!/bin/bash
# ============================================================
# BIGSHADOW LABS | Shadow Core Security
# ------------------------------------------------------------
# Module:  CypherX Shield
# Version: 0.1.0 Alpha "Genesis"
# ------------------------------------------------------------
# @Author:     CypherWolf
# @File:       cpx_ghost.sh
# @Description: validacion de navegacion anonina
# ============================================================


#Librerias
source /bsl-sctx/Shadow_CoreX/Core/Lib/scx_lib.sh

# 1. Detectar interfaz física (ignora virtuales como proton0, lo, veth)
INTERFACE=$(ip -o link show | awk -F': ' '{print $2}' | grep -E '^(eth|wlan|enp|wlp)' | head -n 1)

if [ "$1" == "on" ]; then
    echo "--- Activando Modo Fantasma en $INTERFACE ---"
    
    # Solo intentamos cambiar la MAC si la interfaz existe
    if [ ! -z "$INTERFACE" ]; then
        echo "[1/3] Rotando dirección MAC en $INTERFACE..."
        sudo ip link set dev $INTERFACE down
        sudo macchanger -r $INTERFACE > /dev/null 2>&1
        sudo ip link set dev $INTERFACE up
    fi
    
    echo "[2/3] Iniciando Tor y Privoxy..."
    sudo systemctl start tor
    sudo systemctl start privoxy
    
    echo "[3/3] Verificando..."
    IP=$(curl -s https://ifconfig.me)
    echo "Tu nueva IP pública es: $IP"
    echo -e "🛡️ Modo Fantasma: ACTIVADO"

elif [ "$1" == "off" ]; then
    echo "--- Desactivando Modo Fantasma ---"
    sudo systemctl stop tor
    sudo systemctl stop privoxy
    echo "🔓 Modo Fantasma: DESACTIVADO. (Reconecta tu VPN si es necesario)"
else
    echo "Uso: ./ghost_mode.sh {on|off}"
fi
