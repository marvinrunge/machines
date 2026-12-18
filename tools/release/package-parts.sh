#!/bin/bash
# Packs a complete package's folder into downloads for a GitHub release, each under its 2 GiB limit:
# <name>-game.zip|tar.gz (the game) and <name>-assets-1, -2 ... (the asset pack, split by whole files). Each archive
# opens on its own (no multi-volume archives) and all of them extract into the same folder; README-PARTS.txt in each
# says so. Zips for Windows, tar.gz for Linux with the programs' execute bit (tools/release/package_parts.py).
#
#   tools/release/package-parts.sh <folder> <name> <windows|linux>
#
#   LIMIT_MB=1900   the largest part, in MiB (GitHub takes up to 2 GiB a file)
#   OUT=<folder>    where the archives go (default: beside the folder)
# The archives' paths are printed one a line, last, for tools/release/upload-release.sh.
set -e
FOLDER="${1:?the package folder}"
NAME="${2:?name of the downloads, e.g. Machines-Remake-0.9.3-standard-windows}"
SYSTEM="${3:?windows or linux}"
HERE="$(cd "$(dirname "$0")" && pwd)"
[ -d "$FOLDER" ] || { echo "$FOLDER is no folder" >&2; exit 1; }
PY=(python3)
command -v uv > /dev/null && PY=(uv run --no-project python)
"${PY[@]}" "$HERE/package_parts.py" "$FOLDER" "$NAME" "$SYSTEM" --limit-mb "${LIMIT_MB:-1900}" ${OUT:+--out "$OUT"}
