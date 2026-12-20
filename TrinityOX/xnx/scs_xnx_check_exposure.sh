#!/usr/bin/env bash
# TRINITY-SCRIPTS-V1 Codename: SURFACE. Salida comun SCS, sin emoji en app.
# ============================================================
#  Archivo:     scs_xnx_check_exposure.sh
#  Descripción: auditoría de exposición pública, túnel Tor/VPN,
#               fugas DNS y contexto IPinfo para XentinelX
#  Autor:       CypherWolf
#  BigShadow Labs — proyecto SCS
#  Ruta:        SCS/TrinityOX/xnx/scs_xnx_check_exposure.sh
#  Regla SCS: solo terminal embebida, sin notify/GUI/clear/read.
#  Salida: 0 ok, 1 error, 3 falta la librería.
# ============================================================

SCS_LIB="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)/core/lib/scs_lib.sh"
if [[ ! -r "$SCS_LIB" ]]; then
  echo "[!!] No se encontró la librería: $SCS_LIB" >&2
  echo "FIN: ERROR falta scs_lib.sh" >&2
  exit 3
fi
# shellcheck disable=SC1091
source "$SCS_LIB"

obtener_ip_externa() {
  local proxy_args=("$@")
  local ip=""
  local endpoints=("https://ipify.org" "https://icanhazip.com" "https://ifconfig.me")

  for url in "${endpoints[@]}"; do
    ip=$(curl -sL "${proxy_args[@]}" -A "curl/8.0" --connect-timeout 6 --max-time 10 "$url" 2>/dev/null | tr -d '[:space:]')
    # Validar formato IPv4 o IPv6 real (evita HTML o mensajes de error)
    if [[ "$ip" =~ ^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$ ]] || [[ "$ip" =~ ^[0-9a-fA-F:]+:[0-9a-fA-F:]+$ ]]; then
      echo "$ip"
      return 0
    fi
  done
  return 1
}

check_exposure_xentinelx() {
  local alerta=0
  scs_header "XentinelX" "scs_xnx_check_exposure.sh"
  echo -e "$MORA2        ╔══════════════════════════════════════════════════╗$NC"
  echo -e "$MORA2        ║            XentinelX – Vigilando tu huella externa            ║$NC"
  echo -e "$MORA2        ╚══════════════════════════════════════════════════╝$NC"

  echo -e "\n      $XNX Rastreando cómo te ve la red exterior...$NC"

  if ! command -v curl >/dev/null 2>&1; then
    scs_error "Falta curl para consultar exposición externa."
    scs_fin_error "falta curl"
    return 1
  fi

  # 1. Consultar IP pública directa
  local ip_directa
  ip_directa=$(obtener_ip_externa) || ip_directa=""

  if [[ -z "$ip_directa" ]]; then
    scs_warn "Sin salida a internet o bloqueo en consulta externa."
    scs_fin_ok
    return 0
  fi

  echo -e "\n       $MORA IP Pública Visible:$NC $YELLOW$ip_directa$NC"

  # 2. Enriquecer con IPinfo CLI si está disponible
  if [[ "${SCS_ALLOW_IPINFO:-0}" == "1" ]] && command -v ipinfo >/dev/null 2>&1; then
    local ip_info org pais ciudad
    ip_info=$(ipinfo "$ip_directa" -j 2>/dev/null || echo "{}")
    org=$(echo "$ip_info" | python3 -c "import sys,json; print(json.load(sys.stdin).get('org','Desconocido'))" 2>/dev/null)
    pais=$(echo "$ip_info" | python3 -c "import sys,json; print(json.load(sys.stdin).get('country','Desconocido'))" 2>/dev/null)
    ciudad=$(echo "$ip_info" | python3 -c "import sys,json; print(json.load(sys.stdin).get('city','Desconocido'))" 2>/dev/null)
    echo -e "       $MAGENTA Proveedor / ASN:$NC $YELLOW$org ($ciudad, $pais)$NC"
  fi

  # 3. Verificar estado del túnel Tor (SOCKS5 9050)
  echo -e "\n       $MORA Comprobando capa de anonimato Tor...$NC"
  if ss -tln 2>/dev/null | grep -q ":9050 "; then
    local ip_tor
    ip_tor=$(obtener_ip_externa --socks5-hostname 127.0.0.1:9050) || ip_tor=""
    if [[ -n "$ip_tor" && "$ip_tor" != "$ip_directa" ]]; then
      echo -e "       $GREEN✅ Túnel Tor operativo. IP de salida oculta: $ip_tor$NC"
    else
      echo -e "       $RED Puerto 9050 abierto pero el túnel Tor no enruta tráfico.$NC"
      alerta=1
    fi
  else
    echo -e "       $YELLOW⚠ Servicio Tor inactivo (navegación directa expuesta).$NC"
  fi

  # 4. Revisar servidores DNS configurados
  echo -e "\n       $MORA Servidores DNS activos:$NC"
  grep -E '^nameserver' /etc/resolv.conf 2>/dev/null | awk '{print "      ", $2}'

  if [[ "$alerta" -eq 1 ]]; then
    scs_warn "XentinelX detectó una anomalía en tu exposición externa."
  else
    scs_ok "Huella externa auditada correctamente."
  fi

  scs_fin_ok
  return 0
}

check_exposure_xentinelx
exit $?
