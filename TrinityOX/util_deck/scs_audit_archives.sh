#!/usr/bin/env bash
# ============================================================================
# BigShadow Labs | scs_audit_archives.sh
# Revisa los comprimidos viejos SIN abrirlos en el escritorio y SIN
# llenar /tmp.
#
# Por qué existe: abrir un .zip/.7z grande con doble clic en Thunar hace
# que XArchiver lo descomprima en /tmp/xa-.../ . Así se llenó /tmp
# (tmpfs, 2.5 GB) el 2026-12-07: un solo archivo
# /tmp/xa-79G1Z3/xa-tmp.decompressed de 2.58 GB. Este script solo
# PRUEBA la integridad (unzip -t, 7z t, tar -tf, gzip -t...), que lee
# sin descomprimir a disco, y manda cualquier temporal a /home,
# nunca a /tmp.
#
# Uso:
#   chmod +x scs_audit_archives.sh
#   ./scs_audit_archives.sh
#       Solo audita. NO borra ni mueve nada.
#   ./scs_audit_archives.sh /home /bsl-bkp
#       Audita solo esos directorios (si existen).
#   ./scs_audit_archives.sh --mover-corruptos
#       Después de auditar, mueve SOLO los marcados CORRUPTO a
#       ~/para-borrar/ (cuarentena, una semana antes de borrar).
#       Nunca mueve los OK, ni los SIN-HERRAMIENTA, ni los que no
#       se pudieron probar. No borra nada, solo mueve.
#
# Reporte: ~/auditoria_comprimidos.txt (en /home, no en /tmp) y
# también sale en pantalla. Manda ese archivo o foto del resumen.
#
# No toca: /bsl-srv, Nextcloud (disco aparte), Timeshift, /tmp.
# No usa sudo. No descomprime nada.
# ============================================================================
set -u
set -o pipefail
SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../.." && pwd)"
LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ -f "$LIB" ]]; then source "$LIB"; else echo "[!!] Sin librería SCS: $LIB" >&2; fi
command -v scs_header >/dev/null && scs_header "Herramientas" "scs_audit_archives.sh"
echo -e "        ╔══════════════════════════════════════════════════╗"
echo -e "        ║                    Auditoría de comprimidos, solo lectura.                ║"
echo -e "        ╚══════════════════════════════════════════════════╝"
echo

MOVER=0
DIRS=()

for arg in "$@"; do
    case "$arg" in
        --mover-corruptos) MOVER=1 ;;
        -h|--help)
            sed -n '2,32p' "$0" | sed 's/^# //; s/^#$//'
            exit 0 ;;
        *) DIRS+=("$arg") ;;
    esac
done

# Directorios por defecto: solo los que existan en su máquina.
if [[ ${#DIRS[@]} -eq 0 ]]; then
    for d in "$HOME" /bsl-bkp /bsl-sctx /media; do
        [[ -d "$d" ]] && DIRS+=("$d")
    done
fi

SALIDA="$HOME/auditoria_comprimidos.txt"
CUARENTENA="$HOME/para-borrar"
# Cualquier temporal de unzip/7z va a /home, nunca a /tmp (tmpfs 2.5 GB).
mkdir -p "$HOME/tmp-auditoria" "$CUARENTENA"
export TMPDIR="$HOME/tmp-auditoria"

# --- Contadores (en bytes) ---
n_ok=0; b_ok=0
n_mal=0; b_mal=0
n_sin=0; b_sin=0
n_noso=0; b_noso=0
declare -a CORRUPTOS=()

hum() {
    # bytes -> legible
    local b=$1
    if [[ $b -ge 1073741824 ]]; then awk -v b="$b" 'BEGIN{printf "%.2f GB", b/1073741824}'
    elif [[ $b -ge 1048576 ]]; then awk -v b="$b" 'BEGIN{printf "%.1f MB", b/1048576}'
    elif [[ $b -ge 1024 ]]; then awk -v b="$b" 'BEGIN{printf "%.0f KB", b/1024}'
    else printf "%s B" "$b"; fi
}

{
echo "=== auditar_comprimidos — $(date '+%Y-%m-%d %H:%M:%S') ==="
echo "Reporte guardado en: $SALIDA"
echo "Directorios buscados: ${DIRS[*]}"
echo "TMPDIR (temporales fuera de /tmp): $TMPDIR"
echo "Modo: $([[ $MOVER -eq 1 ]] && echo 'auditar + mover CORRUPTO a ~/para-borrar' || echo 'solo auditar, NO mueve ni borra nada')"
echo ""
echo "Herramientas detectadas:"
for t in unzip 7z 7za unrar tar gzip xz bzip2 file; do
    if command -v "$t" >/dev/null 2>&1; then echo "  [OK] $t"; else echo "  [--] $t NO instalado"; fi
done
echo "  (Si falta 7z: sudo apt install -y p7zip-full | si falta unrar: sudo apt install -y unrar)"
echo ""
echo "--- Archivos ---"
echo "ESTADO          TAMAÑO   RUTA"
} | tee "$SALIDA"

# Función: clasifica un archivo. Escribe el resultado y actualiza contadores.
# Usa variables globales porque se llama dentro del while con redirección.
auditar_uno() {
    local f="$1"
    local tam estado detalle=""
    tam=$(stat -c%s -- "$f" 2>/dev/null || echo 0)
    local base="${f##*/}"
    local ext="${base##*.}"
    # minúsculas, sin depender de locale
    ext=$(printf '%s' "$ext" | tr '[:upper:]' '[:lower:]')
    local bajo="${base,,}"
    local err=""
    local rc=0

    # .tar.gz / .tar.xz / .tar.bz2 / .tgz antes que el .gz suelto
    if [[ "$bajo" == *.tar.gz || "$bajo" == *.tgz ]]; then
        if tar -tzf "$f" >/dev/null 2>&1; then estado="OK"; else estado="CORRUPTO"; err=$(tar -tzf "$f" 2>&1 >/dev/null | head -1); fi
    elif [[ "$bajo" == *.tar.xz ]]; then
        if tar -tJf "$f" >/dev/null 2>&1; then estado="OK"; else estado="CORRUPTO"; err=$(tar -tJf "$f" 2>&1 >/dev/null | head -1); fi
    elif [[ "$bajo" == *.tar.bz2 || "$bajo" == *.tbz2 ]]; then
        if tar -tjf "$f" >/dev/null 2>&1; then estado="OK"; else estado="CORRUPTO"; err=$(tar -tjf "$f" 2>&1 >/dev/null | head -1); fi
    elif [[ "$bajo" == *.tar ]]; then
        if tar -tf "$f" >/dev/null 2>&1; then estado="OK"; else estado="CORRUPTO"; err=$(tar -tf "$f" 2>&1 >/dev/null | head -1); fi
    elif [[ "$ext" == "zip" ]]; then
        if ! command -v unzip >/dev/null 2>&1; then estado="SIN-HERRAMIENTA"; err="falta unzip"
        elif unzip -t -q -- "$f" >/dev/null 2>&1; then estado="OK"
        else estado="CORRUPTO"; err="unzip -t falló"; fi
    elif [[ "$ext" == "7z" ]]; then
        if command -v 7z >/dev/null 2>&1; then
            if 7z t -y -- "$f" >/dev/null 2>&1; then estado="OK"; else estado="CORRUPTO"; err="7z t falló"; fi
        elif command -v 7za >/dev/null 2>&1; then
            if 7za t -y -- "$f" >/dev/null 2>&1; then estado="OK"; else estado="CORRUPTO"; err="7za t falló"; fi
        else estado="SIN-HERRAMIENTA"; err="falta 7z (sudo apt install -y p7zip-full)"; fi
    elif [[ "$ext" == "rar" ]]; then
        if command -v 7z >/dev/null 2>&1; then
            if 7z t -y -- "$f" >/dev/null 2>&1; then estado="OK"; else estado="CORRUPTO"; err="7z t falló"; fi
        elif command -v unrar >/dev/null 2>&1; then
            if unrar t -- "$f" >/dev/null 2>&1; then estado="OK"; else estado="CORRUPTO"; err="unrar t falló"; fi
        else estado="SIN-HERRAMIENTA"; err="falta 7z o unrar"; fi
    elif [[ "$ext" == "gz" ]]; then
        if gzip -t -- "$f" >/dev/null 2>&1; then estado="OK"; else estado="CORRUPTO"; err=$(gzip -t -- "$f" 2>&1 | head -1); fi
    elif [[ "$ext" == "xz" ]]; then
        if xz -t -- "$f" >/dev/null 2>&1; then estado="OK"; else estado="CORRUPTO"; err=$(xz -t -- "$f" 2>&1 | head -1); fi
    elif [[ "$ext" == "bz2" ]]; then
        if bzip2 -t -- "$f" >/dev/null 2>&1; then estado="OK"; else estado="CORRUPTO"; err=$(bzip2 -t -- "$f" 2>&1 | head -1); fi
    else
        estado="NO-SOPORTADO"; err="extensión $ext no probada por este script"
    fi

    printf "%-15s %8s   %s" "$estado" "$(hum "$tam")" "$f" | tee -a "$SALIDA"
    if [[ -n "$err" ]]; then printf "  — %s" "$err" | tee -a "$SALIDA"; fi
    echo | tee -a "$SALIDA"

    case "$estado" in
        OK)              n_ok=$((n_ok+1));   b_ok=$((b_ok+tam)) ;;
        CORRUPTO)        n_mal=$((n_mal+1)); b_mal=$((b_mal+tam)); CORRUPTOS+=("$f") ;;
        SIN-HERRAMIENTA) n_sin=$((n_sin+1)); b_sin=$((b_sin+tam)) ;;
        *)               n_noso=$((n_noso+1)); b_noso=$((b_noso+tam)) ;;
    esac
}

# Buscar sin seguir enlaces que puedan dar vueltas, y sin entrar a
# ~/para-borrar (cuarentena) ni a ~/tmp-auditoria para no re-auditar lo movido.
while IFS= read -r -d '' archivo; do
    auditar_uno "$archivo"
done < <(find "${DIRS[@]}" -type d \( -path "$CUARENTENA" -o -path "$HOME/tmp-auditoria" \) -prune -o -type f \
    \( -iname "*.zip" -o -iname "*.7z" -o -iname "*.rar" -o -iname "*.tar" \
    -o -iname "*.tar.gz" -o -iname "*.tgz" -o -iname "*.tar.xz" \
    -o -iname "*.tar.bz2" -o -iname "*.tbz2" -o -iname "*.gz" \
    -o -iname "*.xz" -o -iname "*.bz2" \) -print0 2>/dev/null | sort -z)

{
echo ""
echo "=== Resumen ==="
echo "OK:              $n_ok archivo(s), $(hum "$b_ok")"
echo "CORRUPTO:        $n_mal archivo(s), $(hum "$b_mal")  <- lo que se puede borrar tras la cuarentena"
echo "SIN-HERRAMIENTA: $n_sin archivo(s), $(hum "$b_sin")  <- NO es corrupto, falta el programa (7z/unrar)"
echo "NO-SOPORTADO:    $n_noso archivo(s), $(hum "$b_noso")"
echo "Total:           $((n_ok+n_mal+n_sin+n_noso)) archivo(s), $(hum $((b_ok+b_mal+b_sin+b_noso)))"
echo ""
echo "Regla: CORRUPTO = el programa de prueba dijo error."
echo "SIN-HERRAMIENTA no se borra: instala el programa y vuelve a correr el script."
echo "Si un CORRUPTO es de iconos que ya actualizaste en otro lado, es el primero en irse."
} | tee -a "$SALIDA"

if [[ $MOVER -eq 1 ]]; then
    {
    echo ""
    echo "=== Mover CORRUPTO a cuarentena: $CUARENTENA ==="
    echo "No se borra nada. Si en una semana no te hizo falta nada, ahí sí borras ~/para-borrar."
    } | tee -a "$SALIDA"
    if [[ ${#CORRUPTOS[@]} -eq 0 ]]; then
        echo "No hay CORRUPTO que mover." | tee -a "$SALIDA"
    else
        for f in "${CORRUPTOS[@]}"; do
            base="${f##*/}"
            destino="$CUARENTENA/$base"
            # Si ya existe uno con ese nombre en cuarentena, no lo pisa.
            if [[ -e "$destino" ]]; then
                destino="$CUARENTENA/$(date '+%Y%m%d')-$base"
            fi
            if mv -- "$f" "$destino" 2>>"$SALIDA"; then
                echo "MOVIDO: $f -> $destino" | tee -a "$SALIDA"
            else
                echo "[!!] No se pudo mover: $f" | tee -a "$SALIDA"
            fi
        done
    fi
    echo "Cuarentena ahora pesa: $(du -sh "$CUARENTENA" 2>/dev/null | cut -f1)" | tee -a "$SALIDA"
else
    {
    echo ""
    echo "No se movió nada. Para mover solo los CORRUPTO a ~/para-borrar, corre:"
    echo "  ./scs_audit_archives.sh --mover-corruptos"
    echo "Y en una semana, si nada te hizo falta, borras ~/para-borrar."
    } | tee -a "$SALIDA"
fi

echo "" | tee -a "$SALIDA"
echo "Listo. Reporte completo en: $SALIDA"
command -v scs_fin_ok >/dev/null && scs_fin_ok || echo "FIN: OK"
