#!/bin/bash
# ============================================================
# BIGSHADOW LABS | Shadow Core Security
# ------------------------------------------------------------
# Module:  CypherX Shield
# Version: 0.1.0 Alpha "Genesis"
# ------------------------------------------------------------
# @Author:     CypherWolf
# @File:       cpx_check.sh
# @Description: validacion de navegacion segura
# ============================================================

#Librerias
source /bsl-sctx/SCS/TrinityOX/lib/common.sh
source /bsl-sctx/SCS/TrinityOX/lib/security.sh

#!/bin/bash
# check.sh - Validación de Seguridad Inicial

echo "--- [1/3] Estado del Firewall ---"
if sudo ufw status | grep -q "Status: active"; then
    echo "✅ UFW Activo"
else
    echo "❌ UFW Inactivo (¡PELIGRO!)"
fi

echo -e "\n--- [2/3] Servicios de Protección ---"
if systemctl is-active --quiet fail2ban; then
    echo "✅ Fail2Ban: Corriendo"
else
    echo "❌ Fail2Ban: Detenido"
fi

echo -e "\n--- [3/3] IP Pública ---"

# Usamos ifconfig.me que devuelve solo la IP en texto plano
IP=$(curl -s https://ifconfig.me)
echo "Tu IP pública es: $IP"

# Usamos ipinfo.io para obtener ubicación/ASN de forma más legible
echo "Información de conexión:"
curl -s ipinfo.io/json | grep -E '"city"|"country"|"org"'
echo "--- Fin del Check ---"
