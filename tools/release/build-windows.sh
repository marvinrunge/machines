#!/bin/bash
# Builds the Windows game archive players download (since 0.9.3): runs the tests, exports the Godot project and adds the
# remake's own data files, the ground textures, the trees and rocks, the player notes and variant.txt. It is the game
# only: no exporter, no upscaler and nothing of the original game. The packaged game downloads its sealed assets itself
# at the first start and after updates (game/scripts/AssetDownload.cs; tools/release/publish-pack.sh puts them on R2)
# and opens them with CD 1.
#   tools/release/build-windows.sh <godot console exe> <version> [standard|experimental]
# The variant (which assets the game downloads) defaults to what the export preset says: standard where it carries the
# feature no_story (main), else experimental (the story branch). The archive is
# build/Machines-Remake-<version>-<variant>-windows.zip with the folder Machines-Remake-<variant> in it (the same for
# every version, so a new one extracts over the old and keeps its assets); the folder is kept in build/windows/.
#   TESTS=0   skips the tests (CI runs them in a job of their own)
set -e
GODOT="${1:?path to the Godot .NET console executable}"
VERSION="${2:?version, e.g. 0.9.3}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
VARIANT="${3:-$(grep -q 'custom_features="no_story"' "$REPO/game/export_presets.cfg" && echo standard || echo experimental)}"
case "$VARIANT" in standard|experimental) ;; *) echo "no variant $VARIANT: standard or experimental" >&2; exit 1 ;; esac
OUT="$REPO/build/windows/Machines-Remake-$VARIANT"
NAME="Machines-Remake-$VERSION-$VARIANT-windows"
echo "building $NAME"

[ "$TESTS" = 0 ] || dotnet test "$REPO/Machines.sln" -c Release

rm -rf "$OUT" "$REPO/build/$NAME.zip"
mkdir -p "$OUT"
# Godot builds the C# assemblies itself; --import first so a fresh checkout has its import cache. No MSBuild nodes or
# compiler server that outlive the build: they keep the Godot console open for minutes after the export.
export MSBUILDDISABLENODEREUSE=1 DOTNET_CLI_USE_MSBUILD_SERVER=0 UseSharedCompilation=false
"$GODOT" --headless --path "$REPO/game" --import
"$GODOT" --headless --path "$REPO/game" --export-release "Windows Desktop" "$OUT/Machines.exe"
# MSBuild's and the compiler's servers keep the console open for minutes after the export: end them.
dotnet build-server shutdown > /dev/null 2>&1 || true
[ -f "$OUT/Machines.exe" ] || { echo "Godot export failed"; exit 1; }

bash "$REPO/tools/release/release-files.sh" "$OUT"
# What the game downloads (AssetDownload.Variant): without this file it would be a plain build with no assets.
printf '%s\n' "$VARIANT" > "$OUT/variant.txt"
bash "$REPO/tools/release/readme.sh" windows "$VERSION" "$VARIANT" | sed 's/$/\r/' > "$OUT/README.txt"
# The program that exchanges the files of an update, and last the list the game updates itself by (GameUpdate).
dotnet publish "$REPO/tools/updater" -c Release -r win-x64 -o "$OUT" -v q --nologo
dotnet run --project "$REPO/tools/update-list" -c Release -- list "$OUT" "$VARIANT" windows "$VERSION" "$(git -C "$REPO" rev-parse --short=12 HEAD)" "$REPO/tools/release/NOTES.md"

# Windows' own tar (bsdtar) writes standard zips; PowerShell 5's Compress-Archive writes backslash paths.
TAR=tar
[ -x /c/Windows/System32/tar.exe ] && TAR=/c/Windows/System32/tar.exe
(cd "$(dirname "$OUT")" && "$TAR" -a -c -f "$REPO/build/$NAME.zip" "$(basename "$OUT")")
du -h "$REPO/build/$NAME.zip" | sed 's/^/built /'
