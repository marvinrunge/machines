#!/bin/bash
# Exports the classic models from your own copy of the game into classic/models (git-ignored):
#   C:\msys64\usr\bin\bash.exe -lc "/c/Projekte/machines/tools/classic-export/run.sh /c/Users/<you>/Downloads/Machines"
set -e
# The MSYS2 tree: UCRT64 if its gcc is installed, else MinGW64. MSYS2 dropped SDL2_image from MinGW64 in
# December 2026, so new setups (and CI) use UCRT64; an older MinGW64 install that still has it keeps working.
TREE=/ucrt64; [ -x $TREE/bin/gcc.exe ] || TREE=/mingw64
export PATH=$TREE/bin:/ucrt64/bin:/usr/bin:$PATH
GAME="${1:?path to your Machines game folder}"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
mkdir -p "$REPO/classic"
# The Godot client loads textures and map images straight from the game folder.
cygpath -m "$GAME" > "$REPO/classic/game_path.txt"
"$HERE/model-list.sh" "$REPO/data/original" > "$REPO/classic/models.txt"
timeout 1800 "$HERE/build/classic_export.exe" "$GAME" "$REPO/classic/models.txt" "$REPO/classic/models" "$REPO/data/original/sounds/snddef64.dat" > "$REPO/classic/export.log" 2>&1 || true
tail -15 "$REPO/classic/export.log"

# Terrain: every planet the game copy has a persisted surface for (pdata/<planet>.psb), one run each.
# The .psf and .env come from data/original; the game folder supplies pdata, sky meshes and textures.
mkdir -p "$REPO/classic/planets"
: > "$REPO/classic/planets.log"
for psf in "$REPO"/data/original/models/planet/*/*.psf; do
    name="$(basename "$psf" .psf)"
    [ -f "$GAME/pdata/$name.psb" ] || continue
    timeout 300 "$HERE/build/classic_export.exe" --planet "$GAME" "$(cygpath -m "$psf")" "$(cygpath -m "$REPO/classic/planets/$name")" \
        "$REPO/data/original/sounds/snddef64.dat" 2>&1 | grep -E "^terrain:|rror" | sed "s/^/$name: /" >> "$REPO/classic/planets.log" || true
done
cat "$REPO/classic/planets.log"

# The import format the client expects (ClassicImport.Format).
echo 10 > "$REPO/classic/format.txt"
