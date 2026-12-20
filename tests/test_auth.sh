#!/bin/bash
# ============================================================
# BIGSHADOW LABS | Shadow Core Security
# ------------------------------------------------------------
# Module:  CypherX Shield
# Version: 0.1.0 Alpha "Genesis"
# ------------------------------------------------------------
# @Author:     CypherWolf
# @File:       common.sh
# @Description: Funciones generales (logs, colores, validación)
# ============================================================

source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/../TrinityOX/quarantine/lib/common.sh"
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/../TrinityOX/quarantine/lib/security.sh"

# --- FUNCIONES DE VALIDACIÓN ---
# Aquí combinamos ambas validaciones para tener un control total
verificar_seguridad_sistema() {
    clear
    draw_box "Shadow Core Security - System Boot"
    
    # 1. Validar Nodo (Host)
    # Esto consulta TrinityOX/db/authorized_nodes.txt
    validar_hostname
    
    # 2. Validar Privilegios (Root)
    # Esto verifica si el UID es 0
    access_root
}

# --- EJECUCIÓN PRINCIPAL ---

# Iniciamos el chequeo
verificar_seguridad_sistema

# Si el script llegó a este punto, significa que el Host es válido
# Y que tenemos permisos de Root.
echo ""
success_log "Autenticación de Sistema Completada."
typewriter "Bienvenido al núcleo, Operador. Sistema listo."

# A partir de aquí, puedes lanzar tus herramientas de pentesting
# Ejemplo: ./tools/nmap_scan.sh
