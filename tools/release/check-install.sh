#!/bin/bash
# The release check of a game archive's folder (build-windows.sh's build/windows/Machines-Remake-<variant>): copies it
# into a throwaway folder as a player would extract it, lets the real game download its assets from R2 and open them
# with CD 1 (headless: MACHINES_IMPORT with MACHINES_IMPORT_QUIT, the gate skipped, a fresh user folder), compares every
# asset with what they were sealed from, byte for byte (classic/ against the checkout's import, game-copy/ against the
# sealed original part's list), then starts it a second time, which must download nothing. Runs the Windows build (the
# game must run here).
#
#   tools/release/check-install.sh <release folder> <CD 1 .iso, drive or folder of the CD>
#
#   MACHINES_ASSETS_URL=<url or folder>  another bucket than the public one (AssetDownload.Address)
#   CLASSIC=<folder>  the checkout's import to compare with (default: classic/ of the main checkout)
#   WORK=<folder>     where the throwaway installation goes (default build/check-install); KEEP=1 keeps it
set -e
RELEASE="$(cd "${1:?the release folder}" && pwd)"
SOURCE="${2:?CD 1 as a disc image, drive or folder}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
MAIN="$(cd "$REPO" && git rev-parse --path-format=absolute --git-common-dir 2>/dev/null | sed 's#/\.git$##')"
CLASSIC="${CLASSIC:-$( [ -d "$REPO/classic/models" ] && echo "$REPO/classic" || echo "$MAIN/classic" )}"
WORK="${WORK:-$REPO/build/check-install}"

[ -f "$RELEASE/Machines.exe" ] && [ -f "$RELEASE/variant.txt" ] || { echo "$RELEASE is no packaged build for Windows (Machines.exe, variant.txt)" >&2; exit 1; }
VARIANT="$(tr -d '[:space:]' < "$RELEASE/variant.txt")"
case "$VARIANT" in standard) PARTS="-shelved,-built,-meshy" ;; *) PARTS="-shelved" ;; esac
rm -rf "$WORK"
mkdir -p "$WORK/user" "$WORK/home"
cp -a "$RELEASE" "$WORK/game"

run() { # <log>: one start that downloads what is missing and opens it, then quits
    local started=$SECONDS
    (cd "$WORK/game" && APPDATA="$(cygpath -w "$WORK/user" 2>/dev/null || echo "$WORK/user")" MACHINES_HOME="$WORK/home" \
        MACHINES_NO_CD_CHECK=1 MACHINES_IMPORT="$SOURCE" MACHINES_IMPORT_QUIT=1 \
        timeout 7200 ./Machines.exe --headless > "$WORK/$1" 2>&1) || { tail -20 "$WORK/$1"; echo "the start failed" >&2; return 1; }
    grep -E "^(standard|experimental):|import finished|failed" "$WORK/$1" | tail -3
    echo "  took $((SECONDS - started)) s"
}

echo "== first start: downloading the $VARIANT assets and opening them with $SOURCE"
run first.log
TOOL=(dotnet run -c Release --project "$REPO/tools/asset-pack" --)
status=0
echo "== classic/ ($PARTS) against $CLASSIC"
"${TOOL[@]}" compare "$CLASSIC" "$WORK/game/classic" "$PARTS" || status=1
if [ -f "$REPO/build/asset-pack/original/manifest.json" ]; then
    echo "== game-copy/ against the sealed list of the original's files"
    "${TOOL[@]}" compare "$REPO/build/asset-pack/original" "$WORK/game/game-copy" || status=1
fi
du -sh "$WORK/game/classic" "$WORK/game/game-copy"

echo "== second start: nothing to download"
run second.log
grep -q " 0 to download" "$WORK/second.log" || { echo "the second start downloaded again" >&2; status=1; }

[ "$KEEP" = 1 ] || rm -rf "$WORK"
[ $status = 0 ] && echo "release check passed: the downloaded installation is the checkout's, byte for byte" || echo "release check FAILED"
exit $status
