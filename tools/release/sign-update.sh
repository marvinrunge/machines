#!/bin/bash
# Gives the games that are out there the new version: signs the lists CI left on R2 (updates/pending/) with the key in
# ~/.machines-update-key, so every packaged game since 0.9.11 offers the update at its next start (game/scripts/GameUpdate.cs).
# The last step of a release, run by hand: after the archives, the assets' list and the relay.
#   tools/release/sign-update.sh <standard|experimental> <version>
# The key is on this computer only, never in the repository or in CI. Without it no game takes an update any more:
# keep a copy of the file somewhere safe. A new one is made by "tools/update-list ... newkey <file>", and its public half has to
# reach the players in a version they download by hand.
set -e
VARIANT="${1:?standard or experimental}"
VERSION="${2:?version, e.g. 0.9.11}"
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
if command -v uv > /dev/null; then PY=(uv run --no-project python); elif python3 -c "" 2> /dev/null; then PY=(python3); else PY=(python); fi
"${PY[@]}" -I "$REPO/tools/release/r2.py" sign-update "$VARIANT" "$VERSION"
