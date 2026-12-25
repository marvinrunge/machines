#!/bin/bash
# Lets the website read the download lists on R2 (downloads/<variant>/latest.json): the bucket's CORS rules allow GET
# and HEAD from https://marvinrunge.github.io (the game is no browser and needs none). Run once; checks the result with
# a request carrying that Origin against the public address.
#   tools/release/r2-cors.sh [<origin>...]
# Setting CORS needs an R2 token with Admin Read & Write. With an Object Read & Write token R2 answers 403: then paste
# the JSON this prints into the bucket's Settings, CORS Policy, in the Cloudflare dashboard.
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
ORIGINS=("${@:-https://marvinrunge.github.io}")
PUBLIC="${R2_PUBLIC_URL:-https://pub-2f3f79ee7a8b4cfd9f70c379510edfb6.r2.dev}"
if command -v uv > /dev/null; then PY=(uv run --no-project python); elif python3 -c "" 2> /dev/null; then PY=(python3); else PY=(python); fi
if ! "${PY[@]}" -I "$REPO/tools/release/r2.py" cors "${ORIGINS[@]}"; then
    list="$(printf '"%s", ' "${ORIGINS[@]}")"
    cat <<JSON
Paste this into the bucket's Settings, CORS Policy:
[
  {
    "AllowedOrigins": [${list%, }],
    "AllowedMethods": ["GET", "HEAD"],
    "AllowedHeaders": ["*"],
    "MaxAgeSeconds": 3600
  }
]
JSON
fi
echo "check: GET $PUBLIC/downloads/standard/latest.json with Origin ${ORIGINS[0]}"
curl -s -o /dev/null -D - -H "Origin: ${ORIGINS[0]}" "$PUBLIC/downloads/standard/latest.json" | grep -i -E "^HTTP|access-control-allow-origin" || true
