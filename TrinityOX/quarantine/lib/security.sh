#!/bin/bash
# ============================================================
# BIGSHADOW LABS | Shadow Core Security
# ------------------------------------------------------------
# Module:  CypherX Shield
# Version: 0.1.0 Alpha "Genesis"
# ------------------------------------------------------------
# @Author:     CypherWolf
# @File:       security.sh
# @Description:  Funciones de hardening/seguridad (root_check, etc.)
# ============================================================

#Librerias
source TrinityOX/quarantine/lib/common.sh

# --- SEGURIDAD Y VALIDACIÓN DE ENTORNO ---

# Limpiar pantalla y mostrar banner
clear
draw_box "Shadow Core Security - System Check"

# Chequeos básicos
echo ""
info_log "Iniciando diagnóstico de entorno..."

# Verificar si los archivos de log existen, si no, crearlos
if [ ! -f "$LOGFILE" ]; then
    warn_log "Log no encontrado. Creando nuevo archivo de auditoría..."
    touch "$LOGFILE"
    success_log "Log inicializado en $LOGFILE"
else
    success_log "Sistema de logs verificado."
fi

# Función: Verificar Nodo Autorizado

# A futuro: cambiar el hardcode "ShadowUmbrall" por una lectura de archivo de DB
# --- NUEVA FUNCIÓN DE VALIDACIÓN DINÁMICA ---
validar_hostname() {
    local db_file="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)/db/authorized_nodes.txt"
    local actual=$(hostname)

    notify-send "[💀 CypherX] Validando Nodo..." 2>/dev/null
    echo -ne " ${YELLOW}⠋${NC} Verificando nodo en base de datos segura...\n"
    sleep 2
    
    # Verificamos si el archivo existe
    if [[ ! -f "$db_file" ]]; then
        error_log "Archivo de base de datos no encontrado en $db_file. Abortando."
        exit 1
    fi
    # Verificamos si el hostname existe en el archivo (grep -Fx es para match exacto)
    if ! grep -Fxq "$actual" "$db_file"; then
        error_log "Nodo '$actual' NO autorizado. Acceso denegado."
        exit 1
    fi

    success_log "Nodo '$actual' autenticado correctamente."
}


# Función: Verificar Privilegios Root
access_root() {
    if [[ $EUID -ne 0 ]]; then
         error_log "Privilegios insuficientes. Se requiere acceso ROOT."
        notify-send "❌ ERROR DE ACCESO" "Acceso denegado, se requiere root" 2>/dev/null
        # Intentar ejecutar el aviso visual si existe kdialog
        if command -v kdialog &> /dev/null; then
             kdialog --error "Falta Acceso ROOT para Shadow Core Security" 2>/dev/null
        fi
        exit 1
    fi
    success_log "Credenciales Root verificadas."
}

# Función Global para inicializar todo
validar_entorno() {
    validar_hostname
    access_root
}

validar_usuario() {
    local db_users="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)/db/user.db"
    
    echo -e "${CYAN}=== AUTENTICACIÓN REQUERIDA ===${NC}"
    read -p "Usuario: " input_user
    read -s -p "Password: " input_pass
    echo "" # Nueva línea después del password

    # Convertir password a hash para comparar
    local input_hash=$(echo -n "$input_pass" | sha256sum | cut -d ' ' -f 1)

    # Buscar en la base de datos
    # Buscamos la línea que coincida con usuario:hash
    if grep -q "${input_user}:${input_hash}" "$db_users"; then
        success_log "Usuario '$input_user' autenticado."
        return 0
    else
        error_log "Credenciales incorrectas."
        exit 1
    fi
}


# Final
echo ""
typewriter "Sistema de defensa cargado con éxito. Preparado para despliegue."
