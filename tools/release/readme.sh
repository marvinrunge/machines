#!/bin/bash
# The player notes of a game archive: tools/release/README.txt with its START and ORIGINAL sections (up to MUSIC)
# replaced by README-package.txt, whose lines tagged [windows] or [linux], [standard] or [experimental] are kept only
# for that system and variant. {{ASSETS}} becomes what the first start downloads: ASSETS=<text> where given, else the
# sealed sizes of the variant's list (build/asset-pack/<variant>.json, else packs/<variant>.json on R2).
#   tools/release/readme.sh <windows|linux> <version> <standard|experimental>  > README.txt
set -e
OS="${1:?windows or linux}"
VERSION="${2:?version}"
VARIANT="${3:?standard or experimental}"
HERE="$(cd "$(dirname "$0")" && pwd)"
case "$OS" in windows|linux) ;; *) echo "readme.sh: no system $OS" >&2; exit 1 ;; esac
case "$VARIANT" in standard|experimental) ;; *) echo "readme.sh: no download $VARIANT" >&2; exit 1 ;; esac

if [ -z "$ASSETS" ]; then
    if command -v uv > /dev/null; then PY=(uv run --no-project python); elif python3 -c "" 2> /dev/null; then PY=(python3); else PY=(python); fi
    ASSETS="$("${PY[@]}" - "$HERE/../../build/asset-pack/$VARIANT.json" "${R2_PUBLIC_URL:-https://pub-2f3f79ee7a8b4cfd9f70c379510edfb6.r2.dev}/packs/$VARIANT.json" <<'PYTHON' 2> /dev/null || true
import json, os, sys, urllib.request
local, remote = sys.argv[1], sys.argv[2]
try:
    # r2.dev turns away Python's own User-Agent (403).
    data = open(local, "rb").read() if os.path.exists(local) else urllib.request.urlopen(urllib.request.Request(remote, headers={"User-Agent": "MachinesRemake-release/1"}), timeout=30).read()
    files = json.loads(data)["files"]
    size = sum({f["object"]: f["sealedSize"] for f in files}.values())
    print(f"{size / 1024 ** 3:.1f} GB")
except Exception:
    pass
PYTHON
)"
    ASSETS="${ASSETS:-3 GB}"
fi

# This system's and this download's tagged lines without their tag; the others' left out.
package() {
    sed -e 's/\r$//' "$HERE/README-package.txt" | while IFS= read -r line; do
        case "$line" in
            "[$OS]"*) printf '%s\n' "${line#"[$OS]"}" ;;
            "[$VARIANT]"*) printf '%s\n' "${line#"[$VARIANT]"}" ;;
            "[windows]"*|"[linux]"*|"[standard]"*|"[experimental]"*) ;;
            *) printf '%s\n' "$line" ;;
        esac
    done | sed -e "s/{{VERSION}}/$VERSION/g" -e "s/{{VARIANT}}/$VARIANT/g" -e "s/{{ASSETS}}/$ASSETS/g"
}

sed -e 's/\r$//' -e "s/{{VERSION}}/$VERSION/g" "$HERE/README.txt" | BODY="$(package)" awk '
    /^START$/ { skipping = 1; print ENVIRON["BODY"]; print ""; next }
    /^MUSIC$/ { skipping = 0 }
    !skipping { print }
'
