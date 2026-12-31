#!/bin/bash
# Builds the Linux game archive players download, as build-windows.sh does for Windows: runs the tests, exports the Godot
# project with the "Linux" preset (also on Windows: Godot exports for Linux from any system) and adds the remake's own
# data files, the ground textures, the trees and rocks, the player notes and variant.txt. The game only: the packaged
# game downloads its sealed assets itself at the first start and after updates (game/scripts/AssetDownload.cs).
#   tools/release/build-linux.sh <godot console exe> <version> [standard|experimental]
# The variant defaults to what the export preset says (standard with the feature no_story, else experimental). The
# archive is build/Machines-Remake-<version>-<variant>-linux.tar.gz with the folder Machines-Remake-<variant> in it
# and the programs' execute bit; the folder is kept in build/linux/.
# Needs the Godot 4.8 .NET export templates for Linux (linux_release.x86_64 in the templates folder).
#   TESTS=0   skips the tests (they ran for the Windows build of the same commit)
set -e
GODOT="${1:?path to the Godot .NET console executable}"
VERSION="${2:?version, e.g. 0.9.3}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
VARIANT="${3:-$(grep -q 'custom_features="no_story"' "$REPO/game/export_presets.cfg" && echo standard || echo experimental)}"
case "$VARIANT" in standard|experimental) ;; *) echo "no variant $VARIANT: standard or experimental" >&2; exit 1 ;; esac
OUT="$REPO/build/linux/Machines-Remake-$VARIANT"
NAME="Machines-Remake-$VERSION-$VARIANT-linux"
echo "building $NAME"

[ "$TESTS" = 0 ] || dotnet test "$REPO/Machines.sln" -c Release

rm -rf "$OUT" "$REPO/build/$NAME.tar.gz"
mkdir -p "$OUT"
# Godot builds the C# assemblies itself; --import first so a fresh checkout has its import cache. No MSBuild nodes or
# compiler server that outlive the build: they keep the Godot console open for minutes after the export.
export MSBUILDDISABLENODEREUSE=1 DOTNET_CLI_USE_MSBUILD_SERVER=0 UseSharedCompilation=false
"$GODOT" --headless --path "$REPO/game" --import
"$GODOT" --headless --path "$REPO/game" --export-release "Linux" "$OUT/Machines.x86_64"
# MSBuild's and the compiler's servers keep the console open for minutes after the export: end them.
dotnet build-server shutdown > /dev/null 2>&1 || true
[ -f "$OUT/Machines.x86_64" ] || { echo "Godot export failed"; exit 1; }

bash "$REPO/tools/release/release-files.sh" "$OUT"
printf '%s\n' "$VARIANT" > "$OUT/variant.txt"
bash "$REPO/tools/release/readme.sh" linux "$VERSION" "$VARIANT" > "$OUT/README.txt"
# The program that exchanges the files of an update, and last the list the game updates itself by (GameUpdate).
dotnet publish "$REPO/tools/updater" -c Release -r linux-x64 -o "$OUT" -v q --nologo
dotnet run --project "$REPO/tools/update-list" -c Release -- list "$OUT" "$VARIANT" linux "$VERSION" "$(git -C "$REPO" rev-parse --short=12 HEAD)" "$REPO/tools/release/NOTES.md"

# A tar.gz that keeps the programs' execute bit (Windows' tar cannot set it).
# uv where it is (this computer), else a Python that runs (python3 on Linux, python on the Windows runners).
if command -v uv > /dev/null; then PY=(uv run --no-project python); elif python3 -c "" 2> /dev/null; then PY=(python3); else PY=(python); fi
"${PY[@]}" - "$OUT" "$REPO/build/$NAME.tar.gz" <<'EOF'
import os, sys, tarfile
folder, target = sys.argv[1], sys.argv[2]
top = os.path.basename(folder)
programs = {"Machines.x86_64", "Machines.Relay", "Machines.Updater", "createdump"}
def mode(info):
    name = info.name.rsplit("/", 1)[-1]
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    info.mode = 0o755 if info.isdir() or name in programs or name.endswith(".sh") else 0o644
    return info
with tarfile.open(target, "w:gz") as archive:
    archive.add(folder, top, filter=mode)
EOF
du -h "$REPO/build/$NAME.tar.gz" | sed 's/^/built /'
