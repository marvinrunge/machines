#!/bin/bash
# Builds a complete package, the download players get since 0.9.3: the exported game (build-windows.sh's or
# build-linux.sh's folder) with the asset pack beside it (pack/), in two parts, each a folder with its manifest:
#   pack/classic   classic/ of the checkout: the models and terrain exported from the original, the overhauled models
#                  (remake), the HD textures with their compressed caches (hd), the Wired machines, the HD films, the
#                  minimaps and, in the experimental download only, the HD models (built, meshy)
#   pack/original  the original game's own files the game reads (textures, interface pictures, sounds, films with
#                  CD 2's, campaign texts: AssetPack.OriginalNeeded), from an installed copy
# every file sealed under a key that only the game's own files give (models.bin, pdata/m_green.psb, pdata/roller.psb,
# as CD 1 packs them in its cabinet; game/scripts/AssetPack.cs). The game imports nothing: it starts only with CD 1 in
# a drive or its image mounted (game/scripts/DiscGate.cs), and the first start opens the pack with it. Sealed or not,
# the pack is made from the original's assets, which belong to Night Dive Studios: it is meant only for players who
# own the game, and it is never built in CI.
#
#   tools/release/build-complete.sh <version> <standard|experimental> [windows|linux]
#
# Run build-windows.sh (build/Machines-Remake-<version>) or build-linux.sh (build/Machines-Remake-<version>-linux)
# first: its folder is the base. The package is build/Machines-Remake-<version>-<variant>-<os>, and package-parts.sh
# packs it into the downloads (-game, -assets-1 ...), each under GitHub's 2 GiB. The packs are kept between builds in
# build/asset-pack/<variant>/classic and build/asset-pack/original, and only the files that changed are sealed again.
#   standard       everything but the HD models (classic/built, classic/meshy): the Overhauled look with the upscaled
#                  originals. Build it from main (no story: the preset's no_story).
#   experimental   everything: the HD models too. Built from the story branch.
#   CLASSIC=<folder>  the import with every look made (default: classic/ of the main checkout this worktree belongs to)
#   COPY=<folder>     the installed game copy, with CD 2's films in flics/, whose files are sealed and make the key
#                     (default: the folder classic/game_path.txt names)
#   PARTS=a,b         only those folders of classic/ in the pack (for a quick test; a real package has all)
#   TRAILER=<file>    the remake's trailer as films/trailer.ogv
#   LINK=1            hardlinks the release folder and the pack instead of copying them (same drive)
#   ZIP=0             leaves the downloads out (package-parts.sh)
set -e
VERSION="${1:?version, e.g. 0.9.3}"
VARIANT="${2:?standard or experimental}"
OS="${3:-windows}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
fail() { echo "$*" >&2; exit 1; }
if [ -n "$CI" ] || [ -n "$GITHUB_ACTIONS" ]; then
    fail "build-complete.sh seals assets made from the original and is never built in CI."
fi
# Folders of classic/ that no download carries (shelved models the game never reads) and those only the
# experimental one does.
case "$VARIANT" in
    standard) LEAVE="-shelved,-built,-meshy"; NEEDED="planets remake hd wired films minimaps" ;;
    experimental) LEAVE="-shelved"; NEEDED="planets remake hd built meshy wired films minimaps" ;;
    *) fail "no download $VARIANT: standard or experimental" ;;
esac
case "$OS" in
    windows) BASE="$REPO/build/Machines-Remake-$VERSION"; PROGRAM=Machines.exe ;;
    linux) BASE="$REPO/build/Machines-Remake-$VERSION-linux"; PROGRAM=Machines.x86_64 ;;
    *) fail "no system $OS: windows or linux" ;;
esac

# The main checkout's classic/ when this is a worktree (classic/ is git-ignored and lives there).
MAIN="$(cd "$REPO" && git rev-parse --path-format=absolute --git-common-dir 2>/dev/null | sed 's#/\.git$##')"
CLASSIC="${CLASSIC:-$( [ -d "$REPO/classic/models" ] && echo "$REPO/classic" || echo "$MAIN/classic" )}"
NAME="Machines-Remake-$VERSION-$VARIANT-$OS"
OUT="$REPO/build/$NAME"
PACKS="$REPO/build/asset-pack"

[ -f "$BASE/$PROGRAM" ] || fail "$BASE has no $PROGRAM: run tools/release/build-$OS.sh first"
[ -d "$CLASSIC/models" ] || fail "$CLASSIC has no models: import from the game copy first (tools/classic-export/run.sh or the game's options)"

# The import must be the one this build reads: its format (ClassicImport.Format) and the HD textures' (HdTextures.Format).
want() { sed -n "s/.*public const int Format = \([0-9]*\);.*/\1/p" "$REPO/game/scripts/$1"; }
have() { tr -d '[:space:]' < "$1" 2>/dev/null || echo 0; }
[ "$(have "$CLASSIC/format.txt")" -ge "$(want ClassicImport.cs)" ] || fail "$CLASSIC is format $(have "$CLASSIC/format.txt"), this build wants $(want ClassicImport.cs): import again"
[ "$(have "$CLASSIC/hd/format.txt")" -ge "$(want HdTextures.cs)" ] || fail "$CLASSIC/hd is missing or old: make the HD textures (MACHINES_HD=<game copy>)"
if [ -z "$PARTS" ]; then
    for part in $NEEDED; do
        [ -d "$CLASSIC/$part" ] || fail "$CLASSIC/$part is missing: the $VARIANT download carries it"
    done
fi

# The game copy, whose files are sealed and make the key: the one the import came from, unless COPY names another.
if [ -z "$COPY" ]; then
    COPY="$(tr -d '\r\n' < "$CLASSIC/game_path.txt")"
    case "$COPY" in /*|?:*) ;; *) COPY="$(dirname "$CLASSIC")/$COPY" ;; esac
fi
[ -f "$COPY/flics/podland.smk" ] || [ -f "$COPY/flics/Podland.smk" ] || echo "warning: $COPY has no CD 2 films (flics/podland.smk): the campaign's films will be missing" >&2

TOOL=(dotnet run -c Release --project "$REPO/tools/asset-pack" --)
"${TOOL[@]}" pack "$CLASSIC" "$COPY" "$PACKS/$VARIANT/classic" "${PARTS:-$LEAVE}"
"${TOOL[@]}" pack-original "$COPY" "$PACKS/original"
# The pack must be the checkout's assets, every one of them: the first half of the release check
# (tools/release/check-install.sh is the second, a fresh installation opened with the CD against the same).
"${TOOL[@]}" compare "$CLASSIC" "$PACKS/$VARIANT/classic" "${PARTS:-$LEAVE}"

rm -rf "$OUT"
put() { # <from> <to>
    mkdir -p "$(dirname "$2")"
    if [ "$LINK" = 1 ]; then cp -al "$1" "$2"; else cp -a "$1" "$2"; fi
}
put "$BASE" "$OUT"
# Nothing of an earlier run, and no importer or upscaler: the package imports nothing.
rm -rf "$OUT/saves" "$OUT/replays" "$OUT/classic" "$OUT/game-copy" "$OUT/pack" "$OUT/tools/classic-export" "$OUT/tools/texture-upscale"
rmdir "$OUT/tools" 2>/dev/null || true
put "$PACKS/$VARIANT/classic" "$OUT/pack/classic"
put "$PACKS/original" "$OUT/pack/original"
if [ -n "$TRAILER" ]; then
    [ -f "$TRAILER" ] || fail "TRAILER=$TRAILER is no file"
    mkdir -p "$OUT/films"
    cp -p "$TRAILER" "$OUT/films/trailer.ogv"
fi
# The player notes say what this download is and that the CD must be there.
bash "$REPO/tools/release/readme.sh" "$OS" "$VERSION" "$VARIANT" > "$OUT/README.txt"
[ "$OS" = windows ] && sed -i 's/$/\r/' "$OUT/README.txt"

du -sh "$OUT" | sed 's/^/package: /'
if [ "$ZIP" != 0 ]; then
    bash "$REPO/tools/release/package-parts.sh" "$OUT" "$NAME" "$OS"
else
    echo "built $OUT"
fi
