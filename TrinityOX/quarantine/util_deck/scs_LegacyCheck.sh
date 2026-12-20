#!/usr/bin/env bash
# Verifica si una ISO o USB arranca en BIOS Legacy.
# Autor: CypherWolf / BigShadow Labs
# Ruta: TrinityOX/util_deck/scs_legacy_check.sh
# Homologado para SCS: argumento, sin read, sin clear, sin GUI.
SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../.." && pwd)"
LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ ! -f "$LIB" ]]; then echo "[!!] No se encontró la librería: $LIB" >&2; echo "FIN: ERROR"; exit 3; fi
source "$LIB"

scs_header "Herramientas" "scs_legacy_check.sh"
echo -e "        ╔══════════════════════════════════════════════════╗"
echo -e "        ║                           LegacyCheck – ¿arranca en BIOS Legacy?                  ║"
echo -e "        ╚══════════════════════════════════════════════════╝"
echo
modo="${1:-}"; ruta="${2:-}"
case "$modo" in
  iso)
    if [[ ! -f "$ruta" ]]; then scs_warn "Archivo no encontrado: $ruta"; echo "FIN: ERROR"; exit 2; fi
    echo "      Analizando ISO: $ruta"
    if command -v isoinfo >/dev/null 2>&1; then
        resultado="$(isoinfo -d -i "$ruta" 2>/dev/null | grep -i boot || true)"
        [[ -n "$resultado" ]] && echo "$resultado" | sed 's/^/      /'
        if echo "$resultado" | grep -qi eltorito; then
            scs_ok "La ISO ES compatible con BIOS Legacy (El Torito)."
        else
            scs_warn "La ISO NO parece compatible con BIOS Legacy."
        fi
    else
        echo "      isoinfo no instalado, reviso con file:"
        file "$ruta" | sed 's/^/      /'
        scs_warn "Instala genisoimage para el chequeo El Torito completo."
    fi
    scs_fin_ok ;;
  usb)
    if [[ ! -b "$ruta" ]]; then scs_warn "Dispositivo inválido: $ruta"; echo "FIN: ERROR"; exit 2; fi
    echo "      Analizando USB: $ruta"
    label="$(lsblk -no PTTYPE "$ruta" 2>/dev/null | head -n1)"
    echo "      Tipo de tabla de particiones: ${label:-desconocido}"
    if [[ "$label" == "dos" ]]; then
        scs_ok "La USB tiene MBR y es compatible con BIOS Legacy."
    else
        scs_warn "La USB NO tiene MBR, puede requerir UEFI."
    fi
    if [[ -r "$ruta" ]]; then
        mbr="$(od -An -tx1 -j 510 -N 2 "$ruta" 2>/dev/null | tr -d ' \n')"
        if [[ "$mbr" == "55aa" ]]; then scs_ok "Boot sector válido detectado (55AA)."
        else scs_warn "Boot sector no válido: ${mbr:-sin lectura}"; fi
    else
        scs_warn "Sin permiso para leer el MBR. Corre con pkexec si necesitas ese dato."
    fi
    scs_fin_ok ;;
  *)
    scs_warn "Uso: scs_legacy_check.sh iso <ruta.iso> | usb </dev/sdX>"
    echo "FIN: ERROR"; exit 2 ;;
esac
