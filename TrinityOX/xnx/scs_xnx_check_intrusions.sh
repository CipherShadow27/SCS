#!/usr/bin/env bash
# Codename: SENTINEL SWEEP (función documentada en docs/scripts_trinityox.md)
# ============================================================
#  Archivo:     scs_xnx_check_intrusions.sh
#  Descripción: escaneo de red de XentinelX, conexiones,
#               vecinos ARP, interfaces promiscuas y sniffers
#  Autor:       CypherWolf
#  BigShadow Labs — proyecto SCS
#  Ruta:        SCS/TrinityOX/xnx/scs_xnx_check_intrusions.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#  Sin sudo: ss/ip/ps en modo lectura. Salida: 0 ok, 3 falta lib.
# ============================================================

SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../.." && pwd)"
SCS_LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ ! -r "$SCS_LIB" ]]; then
  echo "[!!] No se encontró la librería: $SCS_LIB" >&2
  echo "FIN: ERROR falta scs_lib.sh" >&2
  exit 3
fi
# shellcheck disable=SC1091
source "$SCS_LIB"

check_intrusions_xentinelx() {
  local alerta=0
  scs_header "XentinelX" "scs_xnx_check_intrusions.sh"
  echo -e "$MORA2        ╔══════════════════════════════════════════════════╗$NC"
  echo -e "$MORA2        ║                    🧬 XentinelX – Sensores táctiles activados. 🧬                      ║$NC"
  echo -e "$MORA2        ╚══════════════════════════════════════════════════╝$NC"

  echo -e "\n      $XNX Desplegando escaneo profundo de amenazas activas...$NC"

  echo -e "\n       $MORA📡 Revisando conexiones sospechosas...$NC"
  if command -v ss >/dev/null 2>&1; then
    ss -tun state established 2>/dev/null | awk 'NR>1 {print "      ", $4, "->", $5}' | sort -u
    echo -e "\n       $MORA Puertos en escucha:$NC"
    ss -tuln state listening 2>/dev/null | awk 'NR>1 {print "      ", $1, $4}' | sort -u
  else
    scs_warn "No está ss, salto el chequeo de conexiones."
  fi

  echo -e "\n       $MAGENTA 🧠 Revisando tabla ARP...$NC"
  if command -v ip >/dev/null 2>&1; then
    ip neigh 2>/dev/null | awk '{print "      ", $1, $5, $NF}' | sort
  else
    scs_warn "No está ip, salto la tabla de vecinos."
  fi
  echo -e "\n       $MAGENTA 🧠 Tabla de dispositivos conectados revisada.$NC"

  echo -e "\n      $MORA🕵️ Buscando sniffers o interfaces en modo promiscuo..$NC"
  if ip link 2>/dev/null | grep -q PROMISC; then
    echo -e "     $RED Interfaz en modo promiscuo detectada $NC"
    alerta=1
  else
    echo -e "\n     $GREEN Todo limpio, sin intrusos evidentes.$NC"
  fi

  echo -e "\n     $MORA 🔬 Detectando herramientas de sniffing...$NC"
  local suspicious
  suspicious=$(ps aux | grep -Ei 'wireshark|tcpdump|ettercap|dsniff|snort' | grep -v grep)

  if [[ -n "$suspicious" ]]; then
    echo -e "\n      $RED 🚨 Intrusión detectada. Alguien quiere jugar sin permiso...😡$NC"
    echo -e "\n      $RED $suspicious $NC"
    alerta=1
  else
    echo -e "\n    $YELLOW ✨ Todo está bajo mis redes neuronales. Nadie husmea sin que lo sepa...$NC"
  fi

  if [[ "$alerta" -eq 1 ]]; then
    scs_warn "XentinelX detectó algo para revisar, arriba está el detalle."
  else
    scs_ok "Sin intrusos evidentes."
  fi
  scs_fin_ok
  return 0
}

check_intrusions_xentinelx
exit $?
