#!/usr/bin/env bash
# Codename: FORGE (función documentada en docs/scripts_trinityox.md)
# Crea un USB booteable desde una ISO. Escribe en el USB.
# Autor: CypherWolf / BigShadow Labs
# Ruta: TrinityOX/util_deck/scs_usb_forge.sh
# Homologado para SCS: subcomandos, sin read, sin clear, sin GUI.
SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../.." && pwd)"
LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ ! -f "$LIB" ]]; then echo "[!!] No se encontró la librería: $LIB" >&2; echo "FIN: ERROR"; exit 3; fi
source "$LIB"

scs_header "Herramientas" "scs_usb_forge.sh"
echo -e "        ╔══════════════════════════════════════════════════╗"
echo -e "        ║                        ShadowUSBForge – USB booteable desde ISO.             ║"
echo -e "        ║                        OJO: grabar BORRA todo el USB elegido.                ║"
echo -e "        ╚══════════════════════════════════════════════════╝"
echo
modo="${1:-list}"
case "$modo" in
  list|listar)
    echo "      Discos detectados (RM=1 es removible, ahí va el USB):"
    lsblk -o NAME,SIZE,TYPE,RM,MOUNTPOINTS,MODEL | sed 's/^/      /'
    scs_ok "Elige el disco completo, ej. /dev/sdb, nunca una partición."
    scs_fin_ok ;;
  write|grabar)
    iso="${2:-}"; disp="${3:-}"; confirmar="${4:-}"
    if [[ "$confirmar" != "--confirmar" ]]; then
        scs_warn "Sin --confirmar no se graba nada. La UI confirma dos veces antes."
        echo "FIN: ERROR"; exit 2
    fi
    if [[ $EUID -ne 0 ]]; then
        scs_warn "Grabar necesita root. Desde SCS va con pkexec."
        echo "FIN: ERROR"; exit 2
    fi
    if [[ ! -f "$iso" ]]; then scs_warn "ISO no encontrada: $iso"; echo "FIN: ERROR"; exit 2; fi
    if [[ ! -b "$disp" ]]; then scs_warn "Dispositivo inválido: $disp"; echo "FIN: ERROR"; exit 2; fi
    tipo="$(lsblk -dno TYPE "$disp" 2>/dev/null)"
    removible="$(lsblk -dno RM "$disp" 2>/dev/null)"
    if [[ "$tipo" != "disk" ]]; then
        scs_warn "$disp no es un disco completo (tipo: ${tipo:-?}). Elige /dev/sdX, no /dev/sdX1."
        echo "FIN: ERROR"; exit 2
    fi
    if [[ "$removible" != "1" ]]; then
        scs_warn "$disp no es removible. Por seguridad no grabo discos internos."
        echo "FIN: ERROR"; exit 2
    fi
    if lsblk -no MOUNTPOINTS "$disp" | grep -qx "/"; then
        scs_warn "$disp contiene la raíz del sistema. Abortado."
        echo "FIN: ERROR"; exit 2
    fi
    echo "      ISO: $iso"
    echo "      Destino: $disp ($(lsblk -dno SIZE,MODEL "$disp"))"
    echo "      Desmontando particiones del USB..."
    for p in $(lsblk -lnpo NAME "$disp" | tail -n +2); do umount "$p" 2>/dev/null || true; done
    echo "      Grabando, no desconectes el USB..."
    if dd if="$iso" of="$disp" bs=4M status=progress conv=fdatasync; then
        sync
        scs_ok "USB grabada y sincronizada. Lista para arrancar."
        scs_fin_ok
    else
        scs_error "dd falló. La USB puede quedar a medias, vuelve a grabarla."
        echo "FIN: ERROR"; exit 1
    fi ;;
  *)
    scs_warn "Uso: scs_usb_forge.sh list | write <iso> </dev/sdX> --confirmar"
    echo "FIN: ERROR"; exit 2 ;;
esac
