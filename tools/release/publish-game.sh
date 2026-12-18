#!/bin/bash
# Puts a variant's game archives (build-windows.sh, build-linux.sh) on Cloudflare R2 for the website: uploads them to
# downloads/<variant>/, writes downloads/<variant>/latest.json (version, date, commit, each file's system, name, address,
# size and SHA-256, and assetsSize: what the game downloads at its first start, from packs/<variant>.json) and deletes
# the older files under downloads/<variant>/. CI runs it for the standard variant on a v* tag.
#
#   tools/release/publish-game.sh <standard|experimental> <version> <archive>... [--dry-run]
#
# The access comes from the environment (CI: secrets R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, variables R2_ACCOUNT_ID,
# R2_BUCKET, R2_PUBLIC_URL) or ~/.machines-r2. --dry-run says what it would do and changes nothing.
set -e
VARIANT="${1:?standard or experimental}"
VERSION="${2:?version, e.g. 0.9.3}"
shift 2
[ $# -gt 0 ] || { echo "no archives to publish" >&2; exit 1; }
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
COMMIT="${GITHUB_SHA:-$(git -C "$REPO" rev-parse HEAD)}"
if command -v uv > /dev/null; then PY=(uv run --no-project python); elif python3 -c "" 2> /dev/null; then PY=(python3); else PY=(python); fi
"${PY[@]}" -I "$REPO/tools/release/r2.py" publish-game "$VARIANT" "$VERSION" "${COMMIT:0:12}" "$@"
