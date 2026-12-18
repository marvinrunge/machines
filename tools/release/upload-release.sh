#!/bin/bash
# Uploads files as assets of a GitHub release, creating the release where it is missing, through GitHub's REST API.
# The token comes from git's credential helper for github.com (git credential fill), the one git push uses; it is never
# printed. Files must each be under 2 GiB (package-parts.sh makes them so); one already in the release is left.
#
#   tools/release/upload-release.sh <tag> <file>... [options]
#     --name <title>        the release's title, where it is created (default: the tag)
#     --body-file <file>    its notes, where it is created (e.g. tools/release/NOTES.md)
#     --prerelease          create it as a pre-release (the experimental downloads: tag experimental-<version>)
#     --target <commitish>  the branch or commit a tag that does not exist yet is made on (default: the default branch)
#     --replace             upload files the release has already again
#     --repo <owner/name>   another repository than origin's
#     --dry-run             only says what it would upload
#
# The website (site/index.html) offers the newest release tagged v* as the standard download and the newest
# pre-release tagged experimental-* as the experimental one, by the assets' names:
#   Machines-Remake-<version>-<standard|experimental>-<windows|linux>-game.zip|tar.gz and -assets-<n>.zip|tar.gz
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
PY=(python3)
command -v uv > /dev/null && PY=(uv run --no-project python)
exec "${PY[@]}" "$HERE/upload_release.py" "$@"
