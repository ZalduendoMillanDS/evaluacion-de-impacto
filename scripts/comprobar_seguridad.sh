#!/bin/sh
# Comprobación de seguridad antes de publicar.
#
# Bloquea: tipos de archivo que suelen llevar metadatos personales o secretos, archivos
# de más de 5 MB, rutas personales del ordenador, claves con forma conocida y los textos
# privados listados en el archivo local .patrones_privados (uno por línea; ese archivo
# nunca se sube: está en .gitignore).
#
# Uso:  sh scripts/comprobar_seguridad.sh            revisa todos los archivos del repositorio
#       sh scripts/comprobar_seguridad.sh --staged   revisa sólo los preparados para commit
#                                                    (es lo que hace el hook de .githooks)

LIMITE_BYTES=5242880          # 5 MB
LINEA_MAX=2000                # se ignoran líneas más largas (imágenes en base64 de los cuadernos)
PRIVADOS=".patrones_privados"

RUTAS='[A-Za-z]:(\\\\|\\)(Users|Usuarios)(\\\\|\\)|/Users/[A-Za-z]|/home/[A-Za-z]|/content/drive|My Drive|Mi unidad'
CLAVES='ghp_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|sk-[A-Za-z0-9]{20,}|xox[abprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----'

if [ "${1:-}" = "--staged" ]; then
    LISTA=$(git diff --cached --name-only --diff-filter=ACMR)
else
    LISTA=$(git ls-files 2>/dev/null)
    if [ -z "$LISTA" ]; then
        LISTA=$(find . -type f ! -path './.git/*' ! -path './.venv/*' ! -path './venv/*' | sed 's|^\./||')
    fi
fi

# Textos privados: líneas no vacías, sin el retorno de carro de Windows
PATRONES=""
if [ -f "$PRIVADOS" ]; then
    PATRONES=$(tr -d '\r' < "$PRIVADOS" | sed '/^[[:space:]]*$/d')
fi

PROBLEMAS=$(printf '%s\n' "$LISTA" | while IFS= read -r f; do
    [ -n "$f" ] || continue
    [ -f "$f" ] || continue
    base=$(basename "$f")

    # 1. Tipos de archivo no permitidos
    case "$base" in
        .patrones_privados|.env|.env.*|*.xlsx|*.xlsm|*.xls|*.docx|*.doc|*.pptx|*.ppt|*.pdf|*.odt|*.ods|*.pem|*.key|*.p12|*.pfx|*.sqlite|*.db)
            echo "  tipo de archivo no permitido: $f"; continue ;;
    esac

    # 2. Tamaño
    tam=$(wc -c < "$f" | tr -d ' ')
    if [ "$tam" -gt "$LIMITE_BYTES" ]; then
        echo "  archivo de más de 5 MB: $f"
    fi

    # 3. Contenido (no se revisan imágenes ni este propio script, que contiene los patrones)
    case "$base" in
        *.png|*.jpg|*.jpeg|*.gif|*.ico|*.svg) continue ;;
    esac
    [ "$f" = "scripts/comprobar_seguridad.sh" ] && continue

    if awk -v m="$LINEA_MAX" 'length($0) <= m' "$f" | grep -E -q "$RUTAS"; then
        echo "  ruta personal en: $f"
    fi
    if awk -v m="$LINEA_MAX" 'length($0) <= m' "$f" | grep -E -q "$CLAVES"; then
        echo "  posible clave o token en: $f"
    fi
    if [ -n "$PATRONES" ]; then
        printf '%s\n' "$PATRONES" | while IFS= read -r p; do
            if awk -v m="$LINEA_MAX" 'length($0) <= m' "$f" | grep -F -i -q -- "$p"; then
                echo "  texto privado en: $f"
            fi
        done
    fi
done)

if [ -n "$PROBLEMAS" ]; then
    echo "Comprobación de seguridad: PROBLEMAS ENCONTRADOS"
    printf '%s\n' "$PROBLEMAS"
    echo "Corrige lo anterior antes de publicar."
    exit 1
fi
echo "Comprobación de seguridad: correcta."
