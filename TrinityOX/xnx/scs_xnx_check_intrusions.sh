#!/usr/bin/env bash
# TRINITY-SCRIPTS-V1 Codename: SENTINEL SWEEP. Salida comun SCS, sin emoji en app.
# ============================================================
#  Archivo:     scs_xnx_check_intrusions.sh
#  Descripción: escaneo de red de XentinelX, conexiones + IPinfo,
#               línea base de MACs ARP, interfaces promiscuas y sniffers
#  Autor:       CypherWolf
#  BigShadow Labs — proyecto SCS
#  Ruta:        SCS/TrinityOX/xnx/scs_xnx_check_intrusions.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#  Sin sudo: ss/ip/ps en modo lectura. Salida: 0 ok, 3 falta lib.
# ============================================================

SCS_LIB="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)/core/lib/scs_lib.sh"
if [[ ! -r "$SCS_LIB" ]]; then
  echo "[!!] No se encontró la librería: $SCS_LIB" >&2
  echo "FIN: ERROR falta scs_lib.sh" >&2
  exit 3
fi
# shellcheck disable=SC1091
source "$SCS_LIB"

check_intrusions_xentinelx() {
  local alerta=0
  local baseline_dir="${HOME}/.config/scs"
  local mac_whitelist="${baseline_dir}/known_macs.txt"
  [[ "${SCS_BASELINE_WRITE:-0}" == "1" ]] && mkdir -p "$baseline_dir" || true

  scs_header "XentinelX" "scs_xnx_check_intrusions.sh"
  echo -e "$MORA2        ╔══════════════════════════════════════════════════╗$NC"
  echo -e "$MORA2        ║                     XentinelX – Sensores táctiles activados.                       ║$NC"
  echo -e "$MORA2        ╚══════════════════════════════════════════════════╝$NC"

  echo -e "\n      $XNX Desplegando escaneo profundo de amenazas activas...$NC"

  # 1. Conexiones establecidas + Inteligencia IPinfo para destinos externos
  echo -e "\n       $MORA Revisando conexiones sospechosas...$NC"
  if command -v ss >/dev/null 2>&1; then
    local conns
    conns=$(ss -tun state established 2>/dev/null | awk 'NR>1 {print $4 " -> " $5}' | sort -u)
    if [[ -n "$conns" ]]; then
      echo "$conns" | sed 's/^/       /'
    else
      echo -e "       $GREEN Sin conexiones externas establecidas.$NC"
    fi

    # Enriquecimiento ligero con IPinfo CLI (máx 6 IPs externas únicas)
    if [[ "${SCS_ALLOW_IPINFO:-0}" == "1" ]] && command -v ipinfo >/dev/null 2>&1 && [[ -n "$conns" ]]; then
      echo -e "\n       $MAGENTA Inteligencia IPinfo de destinos externos:$NC"
      local ext_ips
      ext_ips=$(echo "$conns" | awk '{print $3}' | sed -E 's/^\[?([^\]]+)\]?:[0-9]+$/\1/' | \
                grep -Ev '^(127\.|10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[0-1])\.|::1|fe80:)' | sort -u | head -n 6)

      if [[ -n "$ext_ips" ]]; then
        while IFS= read -r ip; do
          [[ -z "$ip" ]] && continue
          local info org pais
          info=$(ipinfo "$ip" -j 2>/dev/null || echo "{}")
          org=$(echo "$info" | python3 -c "import sys,json; print(json.load(sys.stdin).get('org','Desconocido'))" 2>/dev/null)
          pais=$(echo "$info" | python3 -c "import sys,json; print(json.load(sys.stdin).get('country','??'))" 2>/dev/null)
          echo -e "       $YELLOW• $ip$NC -> $org [$pais]"
        done <<< "$ext_ips"
      else
        echo -e "       $GREEN Solo tráfico de red local detectado.$NC"
      fi
    fi

    echo -e "\n       $MORA Puertos en escucha:$NC"
    ss -tuln state listening 2>/dev/null | awk 'NR>1 {print "      ", $1, $4}' | sort -u
  else
    scs_warn "No está ss, salto el chequeo de conexiones."
  fi

  # 2. Tabla ARP + Detección de dispositivos MAC nuevos respecto a la línea base
  echo -e "\n       $MAGENTA  Revisando tabla ARP y huella de dispositivos...$NC"
  if command -v ip >/dev/null 2>&1; then
    local arp_entries
    arp_entries=$(ip neigh 2>/dev/null | awk '/lladdr/ {print $1, $5, $NF}' | sort -u)

    if [[ -n "$arp_entries" ]]; then
      echo "$arp_entries" | sed 's/^/       /'

      if [[ ! -f "$mac_whitelist" ]]; then
        [[ "${SCS_BASELINE_WRITE:-0}" == "1" ]] && echo "$arp_entries" | awk '{print tolower($2)}' | sort -u > "$mac_whitelist" || echo "       [..] Linea base MAC: NO VALIDADO (sin linea base; no se escribe en modo lectura)."
        echo -e "       $YELLOW Línea base creada en $mac_whitelist con dispositivos actuales.$NC"
      else
        local macs_nuevas=0
        while IFS= read -r linea; do
          local ip_vecino mac_vecino
          ip_vecino=$(echo "$linea" | awk '{print $1}')
          mac_vecino=$(echo "$linea" | awk '{print tolower($2)}')
          if [[ -n "$mac_vecino" ]] && ! grep -qx "$mac_vecino" "$mac_whitelist"; then
            echo -e "       $RED Dispositivo NUEVO detectado en LAN: IP=$ip_vecino MAC=$mac_vecino$NC"
            [[ "${SCS_BASELINE_WRITE:-0}" == "1" ]] && echo "$mac_vecino" >> "$mac_whitelist" || true
            macs_nuevas=1
            alerta=1
          fi
        done <<< "$arp_entries"

        if [[ "$macs_nuevas" -eq 0 ]]; then
          echo -e "       $GREEN✅ Todos los dispositivos ARP coinciden con la línea base.$NC"
        fi
      fi
    else
      echo -e "       $YELLOW Sin vecinos ARP activos en caché.$NC"
    fi
  else
    scs_warn "No está ip, salto la tabla de vecinos."
  fi
  echo -e "\n       $MAGENTA  Tabla de dispositivos conectados revisada.$NC"

  # 3. Interfaces en modo promiscuo
  echo -e "\n      $MORA Buscando sniffers o interfaces en modo promiscuo..$NC"
  if ip link 2>/dev/null | grep -q PROMISC; then
    echo -e "     $RED Interfaz en modo promiscuo detectada $NC"
    alerta=1
  else
    echo -e "\n     $GREEN Todo limpio, sin intrusos evidentes.$NC"
  fi

  # 4. Herramientas de sniffing activas
  echo -e "\n     $MORA  Detectando herramientas de sniffing...$NC"
  local suspicious
  suspicious=$(ps aux | grep -Ei 'wireshark|tcpdump|ettercap|dsniff|snort' | grep -v grep)

  if [[ -n "$suspicious" ]]; then
    echo -e "\n      $RED  Intrusión detectada. Alguien quiere jugar sin permiso...$NC"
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
