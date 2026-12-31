#!/usr/bin/env bash
# TRINITY-SCRIPTS-V1 Codename: BEACONWATCH. Salida comun SCS, sin emoji en app.
# ============================================================
#  Archivo:     scs_cpx_beacon_watch.sh
#  Descripción: detección de conexiones persistentes, puertos C2
#               atípicos (RATs) y cruce IPinfo para CypherX
#  Autor:       CypherWolf
#  BigShadow Labs — proyecto SCS
#  Ruta:        SCS/TrinityOX/cpx/scs_cpx_beacon_watch.sh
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

beacon_watch_cypherx() {
  scs_header "CypherX" "scs_cpx_beacon_watch.sh"
  echo -e "$ROJO2        ╔══════════════════════════════════════════════════╗$NC"
  echo -e "$ROJO2        ║      CypherX – Vigilancia de Beacons y C2      ║$NC"
  echo -e "$ROJO2        ╚══════════════════════════════════════════════════╝$NC"

  echo -e "\n      $CPX Analizando sockets activos y conexiones salientes...$NC"

  if ! command -v ss >/dev/null 2>&1; then
    scs_error "Falta ss para inspeccionar sockets de red."
    scs_fin_error "falta ss"
    return 1
  fi

  local ss_raw
  ss_raw=$(ss -tupn state established 2>/dev/null || ss -tun state established 2>/dev/null || echo "")

  local py_exit=0
  python3 - "$ss_raw" <<'EOF' || py_exit=$?
import sys, re, subprocess, json

_, ss_output = sys.argv
PUERTOS_ESTANDAR = {80, 443, 53, 123, 993, 995, 587, 465, 22, 9001, 9050, 9150}
PUERTOS_C2_COMUNES = {4444, 5555, 1337, 31337, 8080, 6667}

conexiones = []
ips_unicas = set()

for line in ss_output.splitlines()[1:]:
    parts = line.split()
    if len(parts) < 5:
        continue

    proto = parts[0]
    peer_addr = parts[4]
    proc_info = " ".join(parts[5:]) if len(parts) > 5 else ""

    m_peer = re.match(r'^\[?([^\]]+)\]?:(\d+)$', peer_addr)
    if not m_peer:
        continue

    remote_ip, remote_port = m_peer.group(1), int(m_peer.group(2))

    # Ignorar tráfico local (loopback y redes privadas)
    if remote_ip.startswith(("127.", "10.", "192.168.", "::1", "fe80:")):
        continue
    if re.match(r'^172\.(1[6-9]|2[0-9]|3[0-1])\.', remote_ip):
        continue

    m_proc = re.search(r'users:\(\("([^"]+)",pid=(\d+)', proc_info)
    proceso = f"{m_proc.group(1)} (PID {m_proc.group(2)})" if m_proc else "usuario_restringido"

    ips_unicas.add(remote_ip)
    conexiones.append({
        "proto": proto,
        "ip": remote_ip,
        "port": remote_port,
        "atipico": remote_port not in PUERTOS_ESTANDAR,
        "proceso": proceso
    })

if not conexiones:
    print("\n       ✅ Sin conexiones externas establecidas en este instante.")
    sys.exit(0)

print(f"\n        Conexiones externas activas: {len(conexiones)} | IPs únicas: {len(ips_unicas)}")

# Verificar si Tor está escuchando localmente en 9050 para distinguir sus nodos de guardia
tor_activo = subprocess.run(["ss", "-tln"], capture_output=True, text=True).stdout.find(":9050 ") != -1

alerta = False
for c in conexiones[:15]:
    es_circuito_tor = tor_activo and c["proceso"] == "usuario_restringido" and c["port"] not in PUERTOS_C2_COMUNES

    if c["atipico"] and not es_circuito_tor:
        alerta = True
        print(f"        PUERTO ATÍPICO [{c['proto'].upper()}]: {c['ip']}:{c['port']} -> Proceso: {c['proceso']}")
    elif es_circuito_tor and c["atipico"]:
        print(f"        CIRCUITO TOR [{c['proto'].upper()}]: {c['ip']}:{c['port']} -> Nodo de guardia")
    else:
        print(f"       • [{c['proto'].upper()}] {c['ip']}:{c['port']} -> {c['proceso']}")

# Enriquecer hasta 6 IPs únicas con IPinfo CLI
try:
    subprocess.run(["which", "ipinfo"] if __import__("os").environ.get("SCS_ALLOW_IPINFO")=="1" else ["false"], capture_output=True, check=True)
    tiene_ipinfo = True
except Exception:
    tiene_ipinfo = False

if tiene_ipinfo and ips_unicas:
    print("\n        Inteligencia de destino (IPinfo):")
    for ip in list(ips_unicas)[:6]:
        try:
            res = subprocess.run(["ipinfo", ip, "-j"], capture_output=True, text=True, timeout=4)
            if res.returncode == 0 and res.stdout.strip():
                data = json.loads(res.stdout)
                org = data.get("org", "Desconocido")
                pais = data.get("country", "??")
                print(f"          -> {ip}: {org} [{pais}]")
        except Exception:
            print(f"          -> {ip}: sin datos IPinfo")

sys.exit(2 if alerta else 0)
EOF

  if [[ "$py_exit" -eq 2 ]]; then
    scs_warn "CypherX detectó conexiones salientes en puertos no estándar (posible C2/RAT)."
  else
    scs_ok "Tráfico saliente dentro de parámetros normales."
  fi

  scs_fin_ok
  return 0
}

beacon_watch_cypherx
exit $?
