#!/usr/bin/env bash
# Codename: SIPHONING (función documentada en docs/scripts_trinityox.md)
# Comparte una carpeta por la red local con updog, puerto 8000.
# Autor: CypherWolf / BigShadow Labs
# Ruta: TrinityOX/util_deck/scs_siphon.sh
# Homologado para SCS: subcomandos, sin read, sin clear, sin GUI.
SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../.." && pwd)"
LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ ! -f "$LIB" ]]; then echo "[!!] No se encontró la librería: $LIB" >&2; echo "FIN: ERROR"; exit 3; fi
source "$LIB"

scs_header "Herramientas" "scs_siphon.sh"
echo -e "        ╔══════════════════════════════════════════════════╗"
echo -e "        ║                        Transfer – carpeta por red local, :8000.             ║"
echo -e "        ║                  OJO: en red compartida, otros la pueden ver.        ║"
echo -e "        ╚══════════════════════════════════════════════════╝"
echo
modo="${1:-status}"
carpeta="${2:-/bsl-srv/shadowtransfer}"
mkdir -p "$HOME/.cache"
PIDFILE="$HOME/.cache/scs_transfer.pid"
LOGFILE="$HOME/.cache/scs_transfer.log"
ip_local="$(hostname -I 2>/dev/null | awk '{print $1}')"
corriendo() { [[ -f "$PIDFILE" ]] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; }
case "$modo" in
  status|estado)
    if corriendo; then
        scs_warn "Transfer ACTIVO en http://${ip_local}:8000 (PID $(cat "$PIDFILE"))."
        echo "      Cualquiera en esta red puede entrar. Detenlo al terminar."
    else
        scs_ok "Transfer detenido. Nada expuesto en el puerto 8000."
    fi
    scs_fin_ok ;;
  start|iniciar)
    if corriendo; then scs_warn "Ya está activo en http://${ip_local}:8000"; scs_fin_ok; exit 0; fi
    if [[ ! -d "$carpeta" ]]; then scs_warn "Carpeta no encontrada: $carpeta"; echo "FIN: ERROR"; exit 2; fi
    UPDOG="$(command -v updog || true)"
    [[ -z "$UPDOG" && -x "$HOME/.venv/bin/updog" ]] && UPDOG="$HOME/.venv/bin/updog"
    [[ -z "$UPDOG" && -x /home/cypherx/.venv/bin/updog ]] && UPDOG=/home/cypherx/.venv/bin/updog
    if [[ -z "$UPDOG" ]]; then
        scs_warn "updog no encontrado. Instálalo en tu venv: pip install updog"
        echo "FIN: ERROR"; exit 3
    fi
    (cd "$carpeta" && nohup "$UPDOG" -p 8000 > "$LOGFILE" 2>&1 & echo $! > "$PIDFILE")
    sleep 1
    if corriendo; then
        scs_warn "Transfer ACTIVO: http://${ip_local}:8000 compartiendo $carpeta"
        echo "      En red compartida otros pueden verlo. Detenlo al terminar."
        scs_fin_ok
    else
        scs_error "updog no arrancó. Revisa $LOGFILE"
        echo "FIN: ERROR"; exit 1
    fi ;;
  stop|detener)
    if corriendo; then
        kill "$(cat "$PIDFILE")" 2>/dev/null || true
        rm -f "$PIDFILE"
        scs_ok "Transfer detenido. Puerto 8000 cerrado."
    else
        rm -f "$PIDFILE"
        scs_ok "Transfer ya estaba detenido."
    fi
    scs_fin_ok ;;
  *)
    scs_warn "Uso: scs_siphon.sh status | start [carpeta] | stop"
    echo "FIN: ERROR"; exit 2 ;;
esac
