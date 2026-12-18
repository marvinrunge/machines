#!/bin/bash
# The player notes of a complete package: tools/release/README.txt with its START and ORIGINAL sections (up to MUSIC)
# replaced by README-package.txt, whose lines tagged [windows] or [linux], [standard] or [experimental] are kept only
# for that system and download.
#   tools/release/readme.sh <windows|linux> <version> <standard|experimental>  > README.txt
set -e
OS="${1:?windows or linux}"
VERSION="${2:?version}"
VARIANT="${3:?standard or experimental}"
HERE="$(cd "$(dirname "$0")" && pwd)"
case "$OS" in windows|linux) ;; *) echo "readme.sh: no system $OS" >&2; exit 1 ;; esac
case "$VARIANT" in standard|experimental) ;; *) echo "readme.sh: no download $VARIANT" >&2; exit 1 ;; esac

# This system's and this download's tagged lines without their tag; the others' left out.
package() {
    sed -e 's/\r$//' "$HERE/README-package.txt" | while IFS= read -r line; do
        case "$line" in
            "[$OS]"*) printf '%s\n' "${line#"[$OS]"}" ;;
            "[$VARIANT]"*) printf '%s\n' "${line#"[$VARIANT]"}" ;;
            "[windows]"*|"[linux]"*|"[standard]"*|"[experimental]"*) ;;
            *) printf '%s\n' "$line" ;;
        esac
    done | sed -e "s/{{VERSION}}/$VERSION/g" -e "s/{{VARIANT}}/$VARIANT/g"
}

sed -e 's/\r$//' -e "s/{{VERSION}}/$VERSION/g" "$HERE/README.txt" | BODY="$(package)" awk '
    /^START$/ { skipping = 1; print ENVIRON["BODY"]; print ""; next }
    /^MUSIC$/ { skipping = 0 }
    !skipping { print }
'
