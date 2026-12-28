#!/bin/bash
# The files beside the exported program that every game archive carries, for build-windows.sh and build-linux.sh: the
# remake's data files, its own planets, the ground textures, the trees and rocks and the licence. Nothing of the
# original game: the packaged game downloads its sealed assets itself (game/scripts/AssetDownload.cs).
#   tools/release/release-files.sh <release folder>
set -e
OUT="${1:?the release folder}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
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
    # A checkout without Git LFS has only pointers there: the game could not read them.
    for model in "$REPO"/models/nature/*.glb; do
        [ "$(head -c 4 "$model")" = glTF ] || { echo "$model is no model: git lfs pull --include=models/nature" >&2; exit 1; }
    done
    mkdir -p "$OUT/models"
    cp -r "$REPO/models/nature" "$OUT/models/nature"
else
    echo "models/nature is missing (tools/blender/build-nature.sh): the release keeps the original trees and rocks"
fi
cp "$REPO/LICENSE.md" "$OUT/LICENSE.md"
