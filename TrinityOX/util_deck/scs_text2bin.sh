#!/usr/bin/env bash
# Convierte texto a binario, byte por byte (UTF-8).
# Autor: CypherWolf / BigShadow Labs
# Ruta: TrinityOX/util_deck/scs_text2bin.sh
# Homologado para SCS: argumento, sin read, sin clear, sin GUI.
SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../.." && pwd)"
LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ ! -f "$LIB" ]]; then echo "[!!] No se encontró la librería: $LIB" >&2; echo "FIN: ERROR"; exit 3; fi
source "$LIB"

scs_header "Herramientas" "scs_text2bin.sh"
echo -e "        ╔══════════════════════════════════════════════════╗"
echo -e "        ║                 Texto a binario, así se guarda por dentro.              ║"
echo -e "        ╚══════════════════════════════════════════════════╝"
echo
texto="$*"
if [[ -z "$texto" ]]; then
    scs_warn "Uso: scs_text2bin.sh <texto>"
    echo "FIN: ERROR"; exit 2
fi
echo "      Texto: $texto"
printf "      Binario: "
printf '%s' "$texto" | od -An -tu1 | awk '{for(k=1;k<=NF;k++){n=$k; s=""; for(i=7;i>=0;i--) s=s (int(n/(2^i))%2); printf "%s ", s}}'
echo
scs_ok "Conversión lista."
scs_fin_ok

