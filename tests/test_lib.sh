#!/bin/bash
# test_lib.sh
# Script para validar la integridad de la librería common.sh

# Cargar la librería
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/../TrinityOX/quarantine/lib/common.sh"

# 1. Probar el header
log_header

# 2. Probar los logs con colores e iconos
info_log "Iniciando sistema de pruebas..."
success_log "Librería cargada correctamente."
warn_log "Esta es una advertencia de prueba."
error_log "Esto es un error de prueba (no te preocupes)."

# 3. Probar las identidades
cypherx_log "CypherX listo para el despliegue."
primenodex_log "PrimeNodeX activando defensas."
xentelnx_log "XentinelX vigilando el tráfico."

# 4. Probar la caja
draw_box "Sistema de Defensa Inicializado"

# 5. Probar el spinner (simulado)
echo -ne "Probando spinner: "
sleep 2 & spinner 
success_log "Spinner verificado."

echo -e "\n${GREEN}=== TODO FUNCIONA CORRECTAMENTE ===${NC}"
