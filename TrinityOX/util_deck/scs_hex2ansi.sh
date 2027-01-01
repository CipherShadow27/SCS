#!/usr/bin/env bash
# Convierte un color HEX a ANSI 256 más cercano.
# Autor: CypherWolf / BigShadow Labs
# Ruta: TrinityOX/util_deck/scs_hex2ansi.sh
# Homologado para SCS: argumento, sin read, sin clear, sin GUI.
SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../.." && pwd)"
LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ ! -f "$LIB" ]]; then echo "[!!] No se encontró la librería: $LIB" >&2; echo "FIN: ERROR"; exit 3; fi
source "$LIB"

scs_header "Herramientas" "scs_hex2ansi.sh"
echo -e "        ╔══════════════════════════════════════════════════╗"
echo -e "        ║                   HEX a ANSI 256, para tus scripts y temas.              ║"
echo -e "        ╚══════════════════════════════════════════════════╝"
echo
hex="${1:-}"
if [[ ! $hex =~ ^#[0-9A-Fa-f]{6}$ ]]; then
    scs_warn "Formato inválido. Uso: scs_hex2ansi.sh #FF00FF"
    echo "FIN: ERROR"; exit 2
fi
r=$((0x${hex:1:2})); g=$((0x${hex:3:2})); b=$((0x${hex:5:2}))
closest=$(awk -v r=$r -v g=$g -v b=$b 'BEGIN{min=100000; c=0; for(i=16;i<232;i++){r1=int((i-16)/36)%6*51; g1=int((i-16)/6)%6*51; b1=(i-16)%6*51; d=(r-r1)^2+(g-g1)^2+(b-b1)^2; if(d<min){min=d; c=i}} print c}')
echo "      Color HEX: $hex  (R=$r G=$g B=$b)"
echo "      ANSI 256 más cercano: $closest"
echo "      Úsalo así: \\e[38;5;${closest}mTexto\\e[0m"
if [[ -t 1 ]]; then echo -e "      \e[38;5;${closest}mEste es el color visual aproximado.\e[0m"; fi
scs_ok "Conversión lista."
scs_fin_ok
