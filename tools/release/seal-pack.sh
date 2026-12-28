#!/bin/bash
# Seals the asset pack of a download variant, which the packaged game downloads itself from Cloudflare R2 (since 0.9.3;
# game/scripts/AssetDownload.cs) and opens with CD 1. Two parts, each a folder with its manifest:
#   build/asset-pack/<variant>/classic  classic/ of the checkout: the models and terrain exported from the original, the
#                                       overhauled models (remake), the HD textures with their compressed caches (hd), the
#                                       Wired machines, the HD films, the minimaps and the HD models (built, meshy): in
#                                       the standard variant only what the game reads of them (hd-set.py, 1.5 of 13 GB)
#   build/asset-pack/original           the original game's own files the game reads (textures, interface pictures,
#                                       sounds, films with CD 2's, campaign texts: AssetPack.OriginalNeeded), from an
#                                       installed copy; the same for both variants
# every file sealed under a key that only the game's own files give (models.bin, pdata/m_green.psb, pdata/roller.psb, as
# CD 1 packs them in its cabinet; game/scripts/AssetPack.cs). Sealing is deterministic (the nonce is derived from the
# path and the file's hash), so a file sealed again is the same bytes, and the standard and the experimental variant
# share on R2 every file they have alike. Only what changed is sealed again. Then build/asset-pack/<variant>.json is the
# list for R2 (tools/release/publish-pack.sh uploads it). Sealed or not, the pack is made from the original's assets,
# which belong to Night Dive Studios: it is meant only for players who own the game, and it is never built in CI.
#
#   tools/release/seal-pack.sh <standard|experimental>
#
#   standard       every look, the HD models as tools/release/hd-set.py picks and packs them into build/hd-set (needs
#                  python; PYTHON=<exe> names one). Seal it from main (no story: the preset's no_story).
#   experimental   everything, classic/built and classic/meshy whole. Sealed from the story branch.
#   CLASSIC=<folder>  the import with every look made (default: classic/ of the main checkout this worktree belongs to)
#   COPY=<folder>     the installed game copy, with CD 2's films in flics/, whose files are sealed and make the key
#                     (default: the folder classic/game_path.txt names)
#   PARTS=a,b         only those folders of classic/ in the pack (for a quick test; a real pack has all)
set -e
VARIANT="${1:?standard or experimental}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
fail() { echo "$*" >&2; exit 1; }
if [ -n "$CI" ] || [ -n "$GITHUB_ACTIONS" ]; then
    fail "seal-pack.sh seals assets made from the original and is never run in CI."
fi
# Folders of classic/ that no variant carries (shelved models the game never reads) and those the standard one takes
# from build/hd-set instead.
case "$VARIANT" in
    standard) LEAVE="-shelved,-built,-meshy"; NEEDED="planets remake hd redraw built meshy wired films minimaps" ;;
    experimental) LEAVE="-shelved"; NEEDED="planets remake hd redraw built meshy wired films minimaps" ;;
    *) fail "no variant $VARIANT: standard or experimental" ;;
esac

# The main checkout's classic/ when this is a worktree (classic/ is git-ignored and lives there).
MAIN="$(cd "$REPO" && git rev-parse --path-format=absolute --git-common-dir 2>/dev/null | sed 's#/\.git$##')"
CLASSIC="${CLASSIC:-$( [ -d "$REPO/classic/models" ] && echo "$REPO/classic" || echo "$MAIN/classic" )}"
PACKS="$REPO/build/asset-pack"
[ -d "$CLASSIC/models" ] || fail "$CLASSIC has no models: import from the game copy first (tools/classic-export/run.sh or the game's options)"

# The import must be the one this build reads: its format (ClassicImport.Format) and the HD textures' (HdTextures.Format).
want() { sed -n "s/.*public const int Format = \([0-9]*\);.*/\1/p" "$REPO/game/scripts/$1"; }
have() { tr -d '[:space:]' < "$1" 2>/dev/null || echo 0; }
[ "$(have "$CLASSIC/format.txt")" -ge "$(want ClassicImport.cs)" ] || fail "$CLASSIC is format $(have "$CLASSIC/format.txt"), this build wants $(want ClassicImport.cs): import again"
[ "$(have "$CLASSIC/hd/format.txt")" -ge "$(want HdTextures.cs)" ] || fail "$CLASSIC/hd is missing or old: make the HD textures (MACHINES_HD=<game copy>)"
if [ -z "$PARTS" ]; then
    for part in $NEEDED; do
        [ -d "$CLASSIC/$part" ] || fail "$CLASSIC/$part is missing: the $VARIANT variant carries it"
    done
fi

# The game copy, whose files are sealed and make the key: the one the import came from, unless COPY names another.
if [ -z "$COPY" ]; then
    COPY="$(tr -d '\r\n' < "$CLASSIC/game_path.txt")"
    case "$COPY" in /*|?:*) ;; *) COPY="$(dirname "$CLASSIC")/$COPY" ;; esac
fi
[ -f "$COPY/flics/podland.smk" ] || [ -f "$COPY/flics/Podland.smk" ] || echo "warning: $COPY has no CD 2 films (flics/podland.smk): the campaign's films will be missing" >&2

# The standard variant's HD models. PARTS leaves them out unless it names them.
MORE=()
if [ "$VARIANT" = standard ] && { [ -z "$PARTS" ] || [[ ",$PARTS," == *,built,* ]]; }; then
    HDSET="$REPO/build/hd-set"
    "${PYTHON:-python}" "$REPO/tools/release/hd-set.py" "$CLASSIC" "$HDSET"
    MORE=("$HDSET")
fi

TOOL=(dotnet run -c Release --project "$REPO/tools/asset-pack" --)
"${TOOL[@]}" pack "$CLASSIC" "$COPY" "$PACKS/$VARIANT/classic" "${PARTS:-$LEAVE}" "${MORE[@]}"
"${TOOL[@]}" pack-original "$COPY" "$PACKS/original"
# The pack must be the checkout's assets, every one of them: the first half of the release check
# (tools/release/check-install.sh is the second, a fresh installation downloaded and opened with the CD against the same).
"${TOOL[@]}" compare "$CLASSIC" "$PACKS/$VARIANT/classic" "${PARTS:-$LEAVE}"
[ ${#MORE[@]} -eq 0 ] || "${TOOL[@]}" compare "${MORE[0]}" "$PACKS/$VARIANT/classic" built,meshy
"${TOOL[@]}" remote "$VARIANT" "$PACKS" "$PACKS/$VARIANT.json"
# Which look needs which file, so the game downloads only the look the player chose. The experimental variant has the
# story, which is told in the remake's look whatever the player chose: its files stay needed by all.
[ "$VARIANT" != standard ] || "${PYTHON:-python}" "$REPO/tools/release/looks.py" "$CLASSIC" "$PACKS/$VARIANT.json"
echo "sealed $PACKS/$VARIANT/classic and $PACKS/original; publish with tools/release/publish-pack.sh $VARIANT"
