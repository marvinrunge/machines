#!/bin/bash
# The release check of a complete package (build-complete.sh): installs it as a player would, into a throwaway
# copy, opens its asset pack with CD 1 using the real game (MACHINES_IMPORT with the gate skipped, a fresh user
# folder), and compares every asset of the installation with the checkout it was built in, byte for byte: classic/
# (the download's looks), game-copy/ (the original's files, against the pack's list), the ground textures and the trees
# and rocks. Anything missing or different fails it, with the list. Runs the Windows package (the game must run here).
#
#   tools/release/check-install.sh <package folder> <CD 1 .iso, drive or folder of the CD>
#
#   CLASSIC=<folder>  the checkout's import to compare with (default: classic/ of the main checkout)
#   PARTS=a,b         compares only those folders of classic/ (for a package built with PARTS); without it the
#                     standard download is compared without the HD models (-shelved,-built,-meshy), the
#                     experimental one without -shelved
#   KEEP=1            keeps the throwaway installation (build/check-install) to look at
# The installation is hardlinked from the package where it can be, so it takes the room of what the opening writes.
set -e
PACKAGE="$(cd "${1:?the folder of the complete package}" && pwd)"
SOURCE="${2:?CD 1 as a disc image, drive or folder}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MAIN="$(cd "$REPO" && git rev-parse --path-format=absolute --git-common-dir 2>/dev/null | sed 's#/\.git$##')"
CLASSIC="${CLASSIC:-$( [ -d "$REPO/classic/models" ] && echo "$REPO/classic" || echo "$MAIN/classic" )}"
WORK="$REPO/build/check-install"

[ -f "$PACKAGE/Machines.exe" ] && [ -f "$PACKAGE/pack/classic/manifest.json" ] || { echo "$PACKAGE is no complete package for Windows (Machines.exe, pack/classic/manifest.json)" >&2; exit 1; }
if [ -z "$PARTS" ]; then
    grep -q '"Path":"built/' "$PACKAGE/pack/classic/manifest.json" && PARTS="-shelved" || PARTS="-shelved,-built,-meshy"
fi
rm -rf "$WORK"
mkdir -p "$WORK"
cp -al "$PACKAGE" "$WORK/game" 2>/dev/null || cp -a "$PACKAGE" "$WORK/game"
mkdir -p "$WORK/user" "$WORK/home"

echo "opening the pack with $SOURCE in a fresh installation ..."
(cd "$WORK/game" && APPDATA="$(cygpath -w "$WORK/user" 2>/dev/null || echo "$WORK/user")" MACHINES_HOME="$WORK/home" \
    MACHINES_NO_CD_CHECK=1 MACHINES_IMPORT="$SOURCE" MACHINES_MENU_SCREENSHOT="$WORK/menu.png,main" \
    timeout 3600 ./Machines.exe > "$WORK/import.log" 2>&1) || true
grep -E "import finished|failed|Done\.|not those|not the first" "$WORK/import.log" | tail -3

TOOL=(dotnet run -c Release --project "$REPO/tools/asset-pack" --)
status=0
echo "== classic/ ($PARTS) against $CLASSIC"
"${TOOL[@]}" compare "$CLASSIC" "$WORK/game/classic" "$PARTS" || status=1
echo "== game-copy/ against the pack's list of the original's files"
"${TOOL[@]}" compare "$PACKAGE/pack/original" "$WORK/game/game-copy" || status=1
for part in textures/polyhaven textures/ambientcg models/nature; do
    if [ -d "$MAIN/$part" ]; then
        echo "== $part"
        "${TOOL[@]}" compare "$MAIN/$part" "$WORK/game/$part" || status=1
    fi
done

[ "$KEEP" = 1 ] || rm -rf "$WORK"
[ $status = 0 ] && echo "release check passed: the installation is the checkout's, byte for byte" || echo "release check FAILED"
exit $status
