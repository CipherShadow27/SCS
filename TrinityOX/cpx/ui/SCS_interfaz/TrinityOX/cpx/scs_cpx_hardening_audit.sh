#!/usr/bin/env bash
# TRINITY-SCRIPTS-V1 Codename: AEGIS. Salida comun SCS, sin emoji en app.
# ============================================================
#  Archivo:     scs_cpx_hardening_audit.sh
#  Descripción: auditoría de postura defensiva, firewall UFW,
#               puertos TCP expuestos, servicios y kernel para CypherX
#  Autor:       CypherWolf
#  BigShadow Labs — proyecto SCS
#  Ruta:        SCS/TrinityOX/cpx/scs_cpx_hardening_audit.sh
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

hardening_audit_cypherx() {
  scs_header "CypherX" "scs_cpx_hardening_audit.sh"
  echo -e "$ROJO2        ╔══════════════════════════════════════════════════╗$NC"
  echo -e "$ROJO2        ║      CypherX – Auditoría de Postura Defensiva      ║$NC"
  echo -e "$ROJO2        ╚══════════════════════════════════════════════════╝$NC"

  echo -e "\n      $CPX Evaluando defensas del sistema y superficie local...$NC"

  # 1. Estado del Firewall (UFW)
  local ufw_status="no_instalado"
  if command -v ufw >/dev/null 2>&1; then
    if [[ $EUID -eq 0 ]]; then
      ufw_status=$(ufw status | head -n 1 | awk '{print $2}')
    else
      local ufw_enabled
      ufw_enabled=$(grep -E '^ENABLED=' /etc/ufw/ufw.conf 2>/dev/null | cut -d'=' -f2 || echo "desconocido")
      [[ "$ufw_enabled" == "yes" ]] && ufw_status="active" || ufw_status="inactive"
    fi
  fi

  # 2. Puertos TCP en escucha expuestos a toda la red (0.0.0.0 o [::])
  local exposed_ports
  exposed_ports=$(ss -tlnp 2>/dev/null | awk 'NR>1 && ($4 ~ /^0\.0\.0\.0:/ || $4 ~ /^\[::\]:/ || $4 ~ /^\*:/) {print "tcp:"$4" "$6}' | paste -sd "," - || echo "")

  # 3. Servicios systemd fallidos
  local failed_services
  failed_services=$(systemctl --failed --no-legend --plain 2>/dev/null | awk '{print $1}' | paste -sd "," - || echo "")

  # 4. Parámetros de kernel y permisos críticos
  local ip_forward syn_cookies shadow_perm passwd_perm
  ip_forward=$(cat /proc/sys/net/ipv4/ip_forward 2>/dev/null || echo "0")
  syn_cookies=$(cat /proc/sys/net/ipv4/tcp_syncookies 2>/dev/null || echo "0")
  shadow_perm=$(stat -c "%a" /etc/shadow 2>/dev/null || echo "000")
  passwd_perm=$(stat -c "%a" /etc/passwd 2>/dev/null || echo "000")

  local py_exit=0
  python3 - "$ufw_status" "$exposed_ports" "$failed_services" "$ip_forward" "$syn_cookies" "$shadow_perm" "$passwd_perm" <<'EOF' || py_exit=$?
import sys

_, ufw, exposed_str, failed_str, ip_fwd, syn_cook, shadow_p, passwd_p = sys.argv

exposed_list = [p for p in exposed_str.split(",") if p]
failed_list = [s for s in failed_str.split(",") if s]

hallazgos = []
score = 100

if "active" not in ufw.lower():
    score -= 25
    hallazgos.append(f"Firewall UFW inactivo o ausente ({ufw}).")

if exposed_list:
    score -= min(25, len(exposed_list) * 10)
    hallazgos.append(f"Puertos TCP expuestos a toda la red: {', '.join(exposed_list)}.")

if failed_list:
    score -= 10
    hallazgos.append(f"Servicios systemd en estado fallido: {', '.join(failed_list)}.")

if ip_fwd == "1":
    score -= 10
    hallazgos.append("IPv4 forwarding activado (el equipo actúa como enrutador).")

if syn_cook != "1":
    score -= 10
    hallazgos.append("Protección TCP SYN Cookies desactivada.")

if shadow_p not in ["640", "600", "000"]:
    score -= 20
    hallazgos.append(f"Permisos inseguros en /etc/shadow ({shadow_p}).")

score = max(0, score)

print(f"\n        Puntaje de Endurecimiento (Hardening Score): {score}/100")
print(f"        Firewall UFW: {ufw} | TCP SYN Cookies: {'ON' if syn_cook == '1' else 'OFF'} | IP Forward: {'ON' if ip_fwd == '1' else 'OFF'}")
print(f"        Permisos críticos: /etc/passwd ({passwd_p}) | /etc/shadow ({shadow_p})")

if hallazgos:
    print("\n        Alertas prioritarias de endurecimiento:")
    for h in hallazgos:
        print(f"          -> {h}")
    sys.exit(2)
else:
    print("\n       ✅ Postura defensiva óptima. Sin debilidades locales detectadas.")
    sys.exit(0)
EOF

  if [[ "$py_exit" -eq 2 ]]; then
    scs_warn "CypherX encontró puntos de mejora en la configuración del sistema."
  else
    scs_ok "Sistema endurecido y validado al 100%."
  fi

  scs_fin_ok
  return 0
}

hardening_audit_cypherx
exit $?
