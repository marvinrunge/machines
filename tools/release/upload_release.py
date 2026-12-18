"""Uploads files as assets of a GitHub release, creating the release where it is missing (see upload-release.sh).

    upload_release.py <tag> <file>... [--repo owner/name] [--name <title>] [--body-file <file>] [--prerelease]
                      [--target <branch or commit>] [--replace] [--dry-run]

The token comes from git's credential helper for github.com (git credential fill), as git push uses it, and is never
printed. A file whose name the release already has is left (--replace uploads it again). Files are streamed, so parts
of nearly 2 GiB need no memory of their size.
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.github.com"
UPLOADS = "https://uploads.github.com"


def token():
    """The github.com password git's credential helper keeps (a token), or the end with a message."""
    answer = subprocess.run(["git", "credential", "fill"], input="protocol=https\nhost=github.com\n\n",
                            capture_output=True, text=True, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    for line in answer.stdout.splitlines():
        if line.startswith("password="):
            return line[len("password="):]
    sys.exit("no token for github.com from git's credential helper (sign in once with git push)")


def repository():
    url = subprocess.run(["git", "remote", "get-url", "origin"], capture_output=True, text=True,
                         cwd=os.path.dirname(os.path.abspath(__file__))).stdout.strip()
    for start in ("https://github.com/", "git@github.com:", "ssh://git@github.com/"):
        if url.startswith(start):
            return url[len(start):].removesuffix(".git").strip("/")
    sys.exit(f"origin ({url}) is no GitHub repository: give --repo owner/name")


def call(method, url, secret, body=None, data=None, size=None, kind="application/json"):
    headers = {"Authorization": f"Bearer {secret}", "Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "machines-release-upload"}
    if body is not None:
        data = json.dumps(body).encode()
    if data is not None:
        headers["Content-Type"] = kind
        headers["Content-Length"] = str(size if size is not None else len(data))
    request = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=3600) as response:
            text = response.read()
            return response.status, json.loads(text) if text else None
    except urllib.error.HTTPError as error:
        text = error.read()
        try:
            return error.code, json.loads(text)
        except ValueError:
            return error.code, {"message": text.decode(errors="replace")}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("tag")
    parser.add_argument("files", nargs="+")
    parser.add_argument("--repo")
    parser.add_argument("--name")
    parser.add_argument("--body-file")
    parser.add_argument("--prerelease", action="store_true")
    parser.add_argument("--target")
    parser.add_argument("--replace", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    for file in args.files:
        if not os.path.isfile(file):
            sys.exit(f"{file} is no file")
        if os.path.getsize(file) >= 2 * 1024 ** 3:
            sys.exit(f"{file} is 2 GiB or larger, more than GitHub takes for one asset: tools/release/package-parts.sh splits it")
    repo = args.repo or repository()
    if args.dry_run:
        print(f"would upload to {repo} release {args.tag}:")
        for file in args.files:
            print(f"  {os.path.basename(file)}  {os.path.getsize(file) / 1048576:.1f} MiB")
        return
    secret = token()

    status, release = call("GET", f"{API}/repos/{repo}/releases/tags/{urllib.parse.quote(args.tag)}", secret)
    if status == 404:
        body = {"tag_name": args.tag, "name": args.name or args.tag, "prerelease": args.prerelease}
        if args.body_file:
            with open(args.body_file, encoding="utf-8") as notes:
                body["body"] = notes.read()
        if args.target:
            body["target_commitish"] = args.target
        status, release = call("POST", f"{API}/repos/{repo}/releases", secret, body=body)
        if status != 201:
            sys.exit(f"creating the release {args.tag} failed ({status}): {release.get('message')}")
        print(f"created the release {args.tag}{' (pre-release)' if args.prerelease else ''}: {release['html_url']}")
    elif status != 200:
        sys.exit(f"reading the release {args.tag} failed ({status}): {release.get('message')}")
    else:
        print(f"release {args.tag}: {release['html_url']}")

    there = {asset["name"]: asset for asset in release.get("assets", [])}
    for file in args.files:
        name = os.path.basename(file)
        if name in there:
            if not args.replace:
                print(f"  {name} is there already (--replace uploads it again)")
                continue
            status, answer = call("DELETE", f"{API}/repos/{repo}/releases/assets/{there[name]['id']}", secret)
            if status != 204:
                sys.exit(f"removing the old {name} failed ({status}): {(answer or {}).get('message')}")
        size = os.path.getsize(file)
        print(f"  uploading {name} ({size / 1048576:.1f} MiB) ...", flush=True)
        with open(file, "rb") as data:
            status, answer = call("POST", f"{UPLOADS}/repos/{repo}/releases/{release['id']}/assets?name={urllib.parse.quote(name)}",
                                  secret, data=data, size=size, kind="application/octet-stream")
        if status != 201:
            sys.exit(f"uploading {name} failed ({status}): {(answer or {}).get('message')}")
        print(f"  {answer['browser_download_url']}")


if __name__ == "__main__":
    main()
