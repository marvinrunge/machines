#!/bin/bash
# Puts a variant's sealed asset pack (tools/release/seal-pack.sh) on Cloudflare R2, where the packaged game downloads it
# (game/scripts/AssetDownload.cs): every sealed file R2 does not have yet as objects/<ab>/<sha256 of its sealed bytes>
# (six at a time, with retries), then the list packs/<variant>.json last, so that a half-finished upload never shows,
# then it deletes every object that no list in packs/ names any more (the other variant's list is read for that; a
# variant without a list has no objects). Only the newest pack of each variant stays. Never in CI: it needs the sealed
# pack, which is made locally from the original's files.
#
#   tools/release/publish-pack.sh <standard|experimental> [--dry-run]
#
# The access comes from the environment or ~/.machines-r2 (R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY,
# R2_BUCKET; tools/release/r2.py). --dry-run says what it would upload and delete and changes nothing.
set -e
VARIANT="${1:?standard or experimental}"
shift
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
PACKS="$REPO/build/asset-pack"
if [ -n "$CI" ] || [ -n "$GITHUB_ACTIONS" ]; then
    echo "publish-pack.sh needs the sealed pack, which is made locally, and never runs in CI." >&2
    exit 1
fi
[ -f "$PACKS/$VARIANT/classic/manifest.json" ] && [ -f "$PACKS/original/manifest.json" ] \
    || { echo "no sealed $VARIANT pack in $PACKS: run tools/release/seal-pack.sh $VARIANT first" >&2; exit 1; }
# The list from the sealed parts as they are now (the original part may have been sealed again for the other variant).
dotnet run -c Release --project "$REPO/tools/asset-pack" -- remote "$VARIANT" "$PACKS" "$PACKS/$VARIANT.json"
if command -v uv > /dev/null; then PY=(uv run --no-project python); elif python3 -c "" 2> /dev/null; then PY=(python3); else PY=(python); fi
"${PY[@]}" -I "$REPO/tools/release/r2.py" publish-pack "$VARIANT" "$PACKS/$VARIANT.json" "$PACKS" "$@"
