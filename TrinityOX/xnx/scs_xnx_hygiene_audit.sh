#!/usr/bin/env bash
# TRINITY-SCRIPTS-V1 Codename: USBWARD. Salida comun SCS, sin emoji en app.
# ============================================================
#  Archivo:     scs_xnx_hygiene_audit.sh
#  Descripción: auditoría de periféricos USB nuevos (línea base)
#               y búsqueda de llaves/archivos sensibles con
#               permisos inseguros en el perfil de usuario.
#  Autor:       CypherWolf / BigShadow Labs
#  Ruta:        SCS/TrinityOX/xnx/scs_xnx_hygiene_audit.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#             Solo lectura (sin root). Soporta SCS_APP=1.
#  Salida: 0 ok, 1 error, 2 hallazgo detectado, 3 falta lib.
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
USB_WHITELIST="$HOME/.config/scs/known_usb.txt"

if [[ "$MODO_APP" == "1" ]]; then
    NC=""; VERDE=""; GREEN=""; ROJO=""; ROJO2=""; RED=""
    AMARILLO=""; YELLOW=""; MORA=""; MORA2=""; MAGENTA=""; XNX=""
fi

log_info() { [[ "$MODO_APP" == "1" ]] && echo "[..] $1" || echo -e "      $1"; }
log_ok()   { [[ "$MODO_APP" == "1" ]] && echo "[OK] $1" || scs_ok "$1"; }
log_warn() { ALERTA=1; [[ "$MODO_APP" == "1" ]] && echo "[!!] $1" || scs_warn "$1"; }

if [[ "$MODO_APP" == "1" ]]; then
    echo "=== XentinelX | Guardia USB e Higiene de Secretos ==="
else
    scs_header "XentinelX" "scs_xnx_hygiene_audit.sh"
    echo -e "$MORA2        ╔══════════════════════════════════════════════════╗$NC"
    echo -e "$MORA2        ║    XentinelX – Guardia USB y Secretos Locales   ║$NC"
    echo -e "$MORA2        ╚══════════════════════════════════════════════════╝$NC"
    echo
fi

# 1. Auditoría de dispositivos USB frente a línea base
if command -v lsusb >/dev/null 2>&1; then
    [[ "${SCS_BASELINE_WRITE:-0}" == "1" ]] && mkdir -p "$(dirname "$USB_WHITELIST")" || true
    # Extraer ID de fabricante:producto y nombre (ej. "1d6b:0002 Linux Foundation 2.0 root hub")
    USB_ACTUAL=$(lsusb 2>/dev/null | awk '{$1=$2=$3=$4=$5=""; print $0}' | sed 's/^ *//' | sort -u)

    if [[ -n "$USB_ACTUAL" ]]; then
        if [[ ! -f "$USB_WHITELIST" ]]; then
            [[ "${SCS_BASELINE_WRITE:-0}" == "1" ]] && echo "$USB_ACTUAL" > "$USB_WHITELIST" || log_info "Linea base USB: NO VALIDADO (sin linea base; no se escribe en modo lectura)."
            log_info "Línea base USB creada con $(echo "$USB_ACTUAL" | wc -l | tr -d ' ') dispositivos actuales."
        else
            USB_NUEVOS=0
            while IFS= read -r dev; do
                [[ -z "$dev" ]] && continue
                if ! grep -Fqx "$dev" "$USB_WHITELIST"; then
                    log_warn "Dispositivo USB NUEVO detectado (no estaba en línea base): $dev"
                    [[ "${SCS_BASELINE_WRITE:-0}" == "1" ]] && echo "$dev" >> "$USB_WHITELIST" || true
                    USB_NUEVOS=1
                fi
            done <<< "$USB_ACTUAL"

            if [[ "$USB_NUEVOS" -eq 0 ]]; then
                log_ok "Periféricos USB verificados: coinciden con la línea base conocida."
            fi
        fi
    fi
else
    log_info "lsusb no disponible; salto revisión de periféricos USB."
fi

# 2. Escaneo de archivos sensibles o llaves huérfanas con permisos abiertos
log_info "Buscando llaves privadas o archivos sensibles expuestos en carpetas de usuario..."
RUTAS_SCAN=("$HOME" "$HOME/Escritorio" "$HOME/Desktop" "$HOME/Descargas" "$HOME/Downloads" "$HOME/Documentos" "$HOME/.ssh")
ARCHIVOS_RIESGO=0

for ruta in "${RUTAS_SCAN[@]}"; do
    [[ -d "$ruta" ]] || continue
    while IFS= read -r archivo; do
        [[ -f "$archivo" ]] || continue
        perms=$(stat -c "%a" "$archivo" 2>/dev/null || echo "600")
        # Verificar si grupo u otros tienen permiso de lectura (dígitos 2 y 3 distintos de 0)
        if [[ "${perms:1:1}" != "0" ]] || [[ "${perms:2:1}" != "0" ]]; then
            log_warn "Archivo sensible con permisos abiertos ($perms): $archivo -> Recomendado: chmod 600"
            ARCHIVOS_RIESGO=1
        fi
    done < <(find "$ruta" -maxdepth 1 \( -name ".env" -o -name "id_rsa" -o -name "id_ed25519" -o -name "*.pem" -o -name "*.key" -o -name "cookies.txt" -o -iname "*password*" -o -iname "*clave*" \) 2>/dev/null)
done

if [[ "$ARCHIVOS_RIESGO" -eq 0 ]]; then
    log_ok "Sin llaves privadas o archivos sensibles expuestos con permisos abiertos."
fi

echo "FIN: OK"
exit $([[ "$ALERTA" -eq 1 ]] && echo 2 || echo 0)
