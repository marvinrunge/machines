#!/bin/bash
# Builds the Android test build: an APK to try on one's own phone whether the game runs there and how fast (a Wired run
# in the classic look, with mouse and keyboard; there is no touch or controller play yet). Not a release: it has no CD
# check and carries nothing of the original game. The assets, classic/ and game-copy/ of an unpacked game, are copied to
# the phone by hand (game/scripts/AndroidStart.cs says where, on the phone too).
#   tools/release/build-android.sh <godot console exe> <version>
# Works on a copy of the project in build/android/src, because phones need their own texture format (ETC2/ASTC): with
# that switched on in the project itself every desktop build would import each texture twice. The story's assets stay
# out, as in the standard variant (feature no_story). The copy is kept, so the next build imports only what changed.
# Needs the Godot 4.8 .NET export templates, and in Godot's editor settings a JDK 17, the Android SDK (build-tools and
# platform 36) and a debug keystore (docs: Exporting for Android).
#   GODOT_ANDROID_KEYSTORE_DEBUG_PATH, _USER, _PASSWORD   another keystore; an update needs the one before
set -e
GODOT="${1:?path to the Godot .NET console executable}"
VERSION="${2:?version, e.g. 0.9.6}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$REPO/build/android"
SRC="$OUT/src"
APK="$OUT/Machines-Remake-$VERSION-android-test.apk"

mkdir -p "$SRC"
# What the last copy had and the project no longer does must not stay: all goes but Godot's import cache.
find "$SRC" -mindepth 1 -maxdepth 1 ! -name game -exec rm -rf {} +
[ ! -d "$SRC/game" ] || find "$SRC/game" -mindepth 1 -maxdepth 1 ! -name .godot -exec rm -rf {} +
(cd "$REPO" && git ls-files --cached --others --exclude-standard game sim net import server tools/wired-bench Directory.Build.props Machines.sln \
    | grep -v '^game/assets/story/' | while IFS= read -r f; do [ ! -f "$f" ] || printf '%s\n' "$f"; done | tar cf - -T -) | tar xf - -C "$SRC"
sed -i 's|^\[rendering\]\r\{0,1\}$|[rendering]\n\ntextures/vram_compression/import_etc2_astc=true|' "$SRC/game/project.godot"
grep -q import_etc2_astc=true "$SRC/game/project.godot"
sed -i "s|^version/name=\"\"|version/name=\"$VERSION-test\"|" "$SRC/game/export_presets.cfg"

# The remake's own data as one file in the APK; the game unpacks it at the first start.
mkdir -p "$SRC/game/android"
if command -v python3 > /dev/null; then PY=python3; else PY=python; fi
"$PY" - "$REPO" "$SRC/game/android/data.zip" <<'EOF'
import os, sys, zipfile
repo, target = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
    for top in ("data/original", "data/maps", "data/planets", "textures/polyhaven", "textures/ambientcg", "models/nature"):
        for folder, folders, files in os.walk(os.path.join(repo, top)):
            folders.sort()
            for name in sorted(files):
                path = os.path.join(folder, name)
                # A fixed time, so the same files make the same archive.
                info = zipfile.ZipInfo(os.path.relpath(path, repo).replace(os.sep, "/"), (2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                with open(path, "rb") as file:
                    archive.writestr(info, file.read())
    archive.write(os.path.join(repo, "LICENSE.md"), "LICENSE.md")
EOF

export MSBUILDDISABLENODEREUSE=1 DOTNET_CLI_USE_MSBUILD_SERVER=0 UseSharedCompilation=false
"$GODOT" --headless --path "$SRC/game" --import
rm -f "$APK"
"$GODOT" --headless --path "$SRC/game" --export-debug "Android" "$APK"
[ -f "$APK" ] || { echo "Godot export failed"; exit 1; }
# Where the C# does not build, Godot only warns and leaves an APK without the game's code, which ends as it starts.
"$PY" - "$APK" <<'EOF' || { rm -f "$APK"; echo "the APK lacks the game's code: see the publish errors above"; exit 1; }
import sys, zipfile
names = zipfile.ZipFile(sys.argv[1]).namelist()
sys.exit(not (any(n.endswith("/Machines.dll") for n in names) and any("libcoreclr" in n or "libmonosgen" in n for n in names)))
EOF
du -h "$APK" | sed 's/^/built /'
