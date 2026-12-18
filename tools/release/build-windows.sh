#!/bin/bash
# Builds the Windows release zip: runs the tests, exports the Godot project, and adds the original data
# files, the classic exporter (when built) and the player notes. Nothing from the game itself is included.
#   tools/release/build-windows.sh <godot console exe> <version> [<packaged exporter folder>]
# The exporter folder is what tools/classic-export/package.sh produced; without it the zip has no importer.
set -e
GODOT="${1:?path to the Godot .NET console executable}"
VERSION="${2:?version, e.g. 0.1.0}"
EXPORTER="${3:-}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$REPO/build/Machines-Remake-$VERSION"
NAME="Machines-Remake-$VERSION-windows"

dotnet test "$REPO/Machines.sln" -c Release

rm -rf "$OUT" "$REPO/build/$NAME.zip"
mkdir -p "$OUT"
# Godot builds the C# assemblies itself; --import first so a fresh checkout has its import cache.
"$GODOT" --headless --path "$REPO/game" --import
"$GODOT" --headless --path "$REPO/game" --export-release "Windows Desktop" "$OUT/Machines.exe"
# MSBuild's and the compiler's servers keep the console open for minutes after the export: end them.
dotnet build-server shutdown > /dev/null 2>&1 || true
[ -f "$OUT/Machines.exe" ] || { echo "Godot export failed"; exit 1; }

mkdir -p "$OUT/data"
cp -r "$REPO/data/original" "$OUT/data/original"
cp -r "$REPO/data/maps" "$OUT/data/maps"
# The remake's own planets: the story's ship decks (GameData.LoadPlanet looks there first).
cp -r "$REPO/data/planets" "$OUT/data/planets"
if [ -n "$EXPORTER" ]; then
    mkdir -p "$OUT/tools"
    cp -r "$EXPORTER" "$OUT/tools/classic-export"
fi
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
# Real-ESRGAN for the HD textures (tools/texture-upscale/fetch.sh), with its licence.
if [ -f "$REPO/tools/texture-upscale/bin/realesrgan-ncnn-vulkan.exe" ]; then
    mkdir -p "$OUT/tools/texture-upscale"
    cp -r "$REPO/tools/texture-upscale/bin" "$OUT/tools/texture-upscale/bin"
fi
cp "$REPO/LICENSE.md" "$OUT/LICENSE.md"
sed "s/{{VERSION}}/$VERSION/g" "$REPO/tools/release/README.txt" > "$OUT/README.txt"

# Windows' own tar (bsdtar) writes standard zips; PowerShell 5's Compress-Archive writes backslash paths.
(cd "$REPO/build" && /c/Windows/System32/tar.exe -a -c -f "$NAME.zip" "$(basename "$OUT")")
echo "built $REPO/build/$NAME.zip"

# The installer around the same folder (tools/release/setup.iss), where Inno Setup 6 is installed (ISCC names it).
ISCC="${ISCC:-}"
for candidate in "$LOCALAPPDATA/Programs/Inno Setup 6/ISCC.exe" "/c/Program Files (x86)/Inno Setup 6/ISCC.exe" "/c/Program Files/Inno Setup 6/ISCC.exe"; do
    [ -z "$ISCC" ] && [ -f "$candidate" ] && ISCC="$candidate"
done
if [ -n "$ISCC" ]; then
    rm -f "$REPO/build/Machines-Remake-$VERSION-setup.exe"
    "$ISCC" -Q "-DVersion=$VERSION" "-DSource=$(cygpath -w "$OUT")" "-O$(cygpath -w "$REPO/build")" "$(cygpath -w "$REPO/tools/release/setup.iss")"
    echo "built $REPO/build/Machines-Remake-$VERSION-setup.exe"
else
    echo "Inno Setup 6 is missing (winget install JRSoftware.InnoSetup): no installer"
fi
