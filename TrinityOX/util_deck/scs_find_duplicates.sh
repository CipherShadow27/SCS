#!/usr/bin/env bash
# ============================================================================
# BigShadow Labs | scs_find_duplicates.sh
# Busca archivos repetidos entre tus particiones SIN borrar nada.
#
# Por qué existe: tienes los mismos respaldos en casi todas las
# particiones (bsl-sctx, bsl-xeroz, bsl-bkp, bsl-umbrall y el disco
# CypherWolf), por eso /bsl-bkp está al 97% y CypherWolf al 100%.
# Antes de borrar hay que saber qué está repetido y dónde está el
# original. Este script solo AUDITA.
#
# Cómo lo hace, en 2 pasos (para no cargar tu Core2Quad con 4.8 GB):
#   1. Agrupa por TAMAÑO: solo los archivos del mismo tamaño pueden
#      ser el mismo archivo. Esto es rápido y no lee el contenido.
#   2. Solo a los del mismo tamaño les saca md5sum, para confirmar
#      que el contenido es idéntico. Dos archivos con mismo tamaño
#      y mismo hash = duplicado real.
#
# Uso:
#   chmod +x scs_find_duplicates.sh
#   ./scs_find_duplicates.sh
#       Audita /home, /bsl-bkp, /bsl-sctx, /bsl-xeroz, /bsl-umbrall
#       y /media (ahí cae CypherWolf cuando está conectado).
#       Solo archivos de 1 MB o más: los chicos no liberan nada.
#   ./scs_find_duplicates.sh /bsl-bkp /media
#       Audita solo esos directorios (si existen).
#
# Reporte: ~/duplicados.txt (en /home, no en /tmp) y también en
# pantalla. Manda ese archivo o foto del resumen.
#
# NO borra ni mueve nada. No tiene opción de borrar: después de ver
# el reporte decides tú qué copia se queda y cuáles se van a
# ~/para-borrar/ una semana, igual que con los comprimidos.
#
# No toca: bsl-snaps (snapshots de Timeshift), bsl-srv, Nextcloud
# (disco aparte), /tmp, ~/para-borrar, node_modules, .venv,
# __pycache__. No usa sudo. Temporales en /home, nunca en /tmp.
# ============================================================================
set -u
set -o pipefail
SCS_SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
SCS_ROOT="$(cd -- "$SCS_SCRIPT_DIR/../.." && pwd)"
LIB="$SCS_ROOT/core/lib/scs_lib.sh"
if [[ -f "$LIB" ]]; then source "$LIB"; else echo "[!!] Sin librería SCS: $LIB" >&2; fi
command -v scs_header >/dev/null && scs_header "Herramientas" "scs_find_duplicates.sh"
echo -e "        ╔══════════════════════════════════════════════════╗"
echo -e "        ║                 Duplicados entre particiones, solo lectura.              ║"
echo -e "        ╚══════════════════════════════════════════════════╝"
echo

DIRS=()
MIN_MB=1
for arg in "$@"; do
    case "$arg" in
        -h|--help)
            sed -n '2,35p' "$0" | sed 's/^# //; s/^#$//'
            exit 0 ;;
        *) DIRS+=("$arg") ;;
    esac
done

# Directorios por defecto: solo los que existan en su máquina.
# OJO: es /bsl-umbrall (con doble l), no /bsl-umbral.
if [[ ${#DIRS[@]} -eq 0 ]]; then
    for d in "$HOME" /bsl-bkp /bsl-sctx /bsl-xeroz /bsl-umbrall /media; do
        [[ -d "$d" ]] && DIRS+=("$d")
    done
fi

SALIDA="$HOME/duplicados.txt"
TRABAJO="$HOME/tmp-auditoria/duplicados"
mkdir -p "$TRABAJO"
export TMPDIR="$HOME/tmp-auditoria"

hum() {
    local b=$1
    if [[ $b -ge 1073741824 ]]; then awk -v b="$b" 'BEGIN{printf "%.2f GB", b/1073741824}'
    elif [[ $b -ge 1048576 ]]; then awk -v b="$b" 'BEGIN{printf "%.1f MB", b/1048576}'
    elif [[ $b -ge 1024 ]]; then awk -v b="$b" 'BEGIN{printf "%.0f KB", b/1024}'
    else printf "%s B" "$b"; fi
}

{
echo "=== buscar_duplicados — $(date '+%Y-%m-%d %H:%M:%S') ==="
echo "Reporte guardado en: $SALIDA"
echo "Directorios buscados: ${DIRS[*]}"
echo "Solo archivos de ${MIN_MB} MB o más (los chicos no liberan espacio)."
echo "Excluidos: bsl-snaps (Timeshift), bsl-srv, Nextcloud, /tmp,"
echo "  ~/para-borrar, node_modules, .venv, __pycache__."
echo "Modo: SOLO AUDITAR. No borra ni mueve nada."
echo ""
} | tee "$SALIDA"

# --- Paso 1: lista tamaño + ruta, ordenada por tamaño ---
# Exclusiones con -prune: snapshots, servidor, Nextcloud, cuarentena,
# librerías reinstalables y cachés. -size +1M = 1 MB o más.
find "${DIRS[@]}" \
    \( -type d \( -name bsl-snaps -o -name bsl-srv -o -name Nextcloud \
        -o -name node_modules -o -name .venv -o -name __pycache__ \
        -o -path "$HOME/para-borrar" -o -path "$HOME/tmp-auditoria" \) -prune \) \
    -o -type f -size +"${MIN_MB}"M -printf '%s\t%p\n' 2>/dev/null \
    | sort -t "$(printf '\t')" -k1,1n > "$TRABAJO/tamanos.txt"

TOTAL=$(wc -l < "$TRABAJO/tamanos.txt")
echo "Archivos de ${MIN_MB} MB o más encontrados: $TOTAL" | tee -a "$SALIDA"
echo "" | tee -a "$SALIDA"

# --- Paso 2: mismo tamaño -> md5sum -> mismo hash = duplicado ---
# Recorre la lista ordenada por tamaño y agrupa. Solo hashea los
# grupos de 2 o más con el mismo tamaño.
: > "$TRABAJO/grupos.txt"
tam_actual=""
declare -a grupo=()

vaciar_grupo() {
    # Hashea el grupo acumulado (mismo tamaño) y guarda los que
    # comparten hash. $1 = tamaño en bytes.
    local tam=$1
    [[ ${#grupo[@]} -lt 2 ]] && return 0
    local tmp_hash="$TRABAJO/hash_tmp.txt"
    : > "$tmp_hash"
    local f h
    for f in "${grupo[@]}"; do
        h=$(md5sum -- "$f" 2>/dev/null | cut -d' ' -f1)
        [[ -n "$h" ]] && printf '%s\t%s\t%s\n' "$h" "$tam" "$f" >> "$tmp_hash"
    done
    # Agrupa por hash: solo los grupos con 2 o más copias van al reporte.
    # Un grupo por línea: las rutas van separadas por " | " para que
    # el ordenado y el resumen no se rompan con saltos de línea.
    sort -t "$(printf '\t')" -k1,1 "$tmp_hash" | awk -F'\t' '
        {
            if ($1 == hash) { n++; lista = lista " | " $3 }
            else {
                if (n >= 2) print tam "\t" n "\t" lista
                hash = $1; tam = $2; n = 1; lista = $3
            }
        }
        END { if (n >= 2) print tam "\t" n "\t" lista }
    ' >> "$TRABAJO/grupos.txt"
}

while IFS=$'\t' read -r tam ruta; do
    [[ -z "$tam" ]] && continue
    if [[ "$tam" != "$tam_actual" ]]; then
        vaciar_grupo "$tam_actual"
        tam_actual="$tam"
        grupo=()
    fi
    grupo+=("$ruta")
done < "$TRABAJO/tamanos.txt"
vaciar_grupo "$tam_actual"

if [[ ! -s "$TRABAJO/grupos.txt" ]]; then
    echo "No se encontraron duplicados de ${MIN_MB} MB o más." | tee -a "$SALIDA"
    echo "Si esperabas ver repetidos chicos, baja el umbral editando MIN_MB=1 arriba." | tee -a "$SALIDA"
    exit 0
fi

# --- Resumen: grupos ordenados por espacio desperdiciado ---
# Desperdiciado por grupo = (copias - 1) * tamaño. La primera copia
# es la que se queda; el resto es lo que se podría liberar.
{
echo "=== Duplicados encontrados (ordenados por lo que liberarías) ==="
echo "Formato: LIBERABLE | TAMAÑO x COPIAS | rutas (la 1a es la que se quedaría)"
echo ""
} | tee -a "$SALIDA"

awk -F'\t' '{ lib = ($1 * ($2 - 1)); print lib "\t" $0 }' "$TRABAJO/grupos.txt" \
    | sort -t "$(printf '\t')" -k1,1nr > "$TRABAJO/grupos_orden.txt"

N_GRUPOS=$(wc -l < "$TRABAJO/grupos_orden.txt")
TOTAL_LIB=0
while IFS=$'\t' read -r lib tam n lista; do
    TOTAL_LIB=$((TOTAL_LIB + lib))
    {
    echo "$(hum "$lib") liberables — $(hum "$tam") x $n copias"
    printf '    %s\n' "$lista" | sed 's/ | /\n    /g'
    echo ""
    } | tee -a "$SALIDA"
done < "$TRABAJO/grupos_orden.txt"

{
echo "=== Resumen ==="
echo "Grupos duplicados: $N_GRUPOS"
echo "Espacio que se liberaría dejando 1 copia de cada uno: $(hum "$TOTAL_LIB")"
echo ""
echo "Regla antes de borrar: revisa el reporte y marca cuál copia es"
echo "el ORIGINAL (normalmente la de /bsl-sctx o la más reciente)."
echo "Las demás van primero a ~/para-borrar/ una semana, no con rm"
echo "directo. Si en esa semana nada te hizo falta, ahí sí se borran."
echo "Y cruza esto con ~/auditoria_comprimidos.txt: si un duplicado"
echo "además está CORRUPTO, ese es el primero en irse."
} | tee -a "$SALIDA"

echo "" | tee -a "$SALIDA"
echo "Listo. Reporte completo en: $SALIDA"
command -v scs_fin_ok >/dev/null && scs_fin_ok || echo "FIN: OK"
