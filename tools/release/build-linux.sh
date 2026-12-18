#!/bin/bash
# Builds the Linux release folder and its tar.gz, as build-windows.sh does for Windows: runs the tests, exports the
# Godot project with the "Linux" preset and adds the original data files, the ground textures, the trees and rocks
# and the player notes. Nothing from the game itself is included, and there is no importer or upscaler: they run on
# Windows only, so on Linux the game gets its assets from the asset pack of a complete package
# (tools/release/build-complete.sh <version> <standard|experimental> linux, which takes this folder as its base).
#   tools/release/build-linux.sh <godot console exe> <version>
# Needs the Godot 4.8 .NET export templates for Linux (linux_release.x86_64 in the templates folder).
#   TESTS=0   skips the tests (they ran for the Windows build of the same commit)
set -e
GODOT="${1:?path to the Godot .NET console executable}"
VERSION="${2:?version, e.g. 0.9.3}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$REPO/build/Machines-Remake-$VERSION-linux"
NAME="Machines-Remake-$VERSION-linux"

[ "$TESTS" = 0 ] || dotnet test "$REPO/Machines.sln" -c Release

rm -rf "$OUT" "$REPO/build/$NAME.tar.gz"
mkdir -p "$OUT"
# Godot builds the C# assemblies itself; --import first so a fresh checkout has its import cache.
"$GODOT" --headless --path "$REPO/game" --import
"$GODOT" --headless --path "$REPO/game" --export-release "Linux" "$OUT/Machines.x86_64"
# MSBuild's and the compiler's servers keep the console open for minutes after the export: end them.
dotnet build-server shutdown > /dev/null 2>&1 || true
[ -f "$OUT/Machines.x86_64" ] || { echo "Godot export failed"; exit 1; }

mkdir -p "$OUT/data"
cp -r "$REPO/data/original" "$OUT/data/original"
cp -r "$REPO/data/maps" "$OUT/data/maps"
# The remake's own planets: the story's ship decks (GameData.LoadPlanet looks there first).
cp -r "$REPO/data/planets" "$OUT/data/planets"
# The ground's detail textures from Poly Haven and the lava from ambientCG (all CC0; tools/terrain-textures/fetch.sh).
bash "$REPO/tools/terrain-textures/fetch.sh"
mkdir -p "$OUT/textures"
cp -r "$REPO/textures/polyhaven" "$OUT/textures/polyhaven"
cp -r "$REPO/textures/ambientcg" "$OUT/textures/ambientcg"
# The trees, rocks and spires built in Blender (tools/blender/build-nature.sh); without them the originals stay.
if [ -d "$REPO/models/nature" ]; then
    mkdir -p "$OUT/models"
    cp -r "$REPO/models/nature" "$OUT/models/nature"
else
    echo "models/nature is missing (tools/blender/build-nature.sh): the release keeps the original trees and rocks"
fi
cp "$REPO/LICENSE.md" "$OUT/LICENSE.md"
# The notes of the standard download; build-complete.sh writes those of its own.
bash "$REPO/tools/release/readme.sh" linux "$VERSION" standard > "$OUT/README.txt"

# A tar.gz that keeps the programs' execute bit (Windows' tar cannot set it): package_parts.py's way, in one part.
PY=(python3)
command -v uv > /dev/null && PY=(uv run --no-project python)
"${PY[@]}" - "$OUT" "$REPO/build/$NAME.tar.gz" <<'EOF'
import os, sys, tarfile
folder, target = sys.argv[1], sys.argv[2]
top = os.path.basename(folder)
programs = {"Machines.x86_64", "Machines.Relay", "createdump"}
def mode(info):
    name = info.name.rsplit("/", 1)[-1]
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    info.mode = 0o755 if info.isdir() or name in programs or name.endswith(".sh") else 0o644
    return info
with tarfile.open(target, "w:gz") as archive:
    archive.add(folder, top, filter=mode)
EOF
echo "built $REPO/build/$NAME.tar.gz"
