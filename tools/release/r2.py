"""Cloudflare R2 (its S3 API) for the releases: the sealed asset pack the game downloads itself and the small game
archives the website offers. Signs its requests with AWS Signature V4 (hmac, hashlib), so it needs nothing installed.

    r2.py ls [<prefix>]                                     keys under a prefix, with their sizes
    r2.py publish-pack <variant> <remote.json> <pack root> [--dry-run]
    r2.py publish-game <variant> <version> <commit> <file>... [--assets-size N] [--dry-run]
    r2.py publish-update <game folder> [--dry-run]          the chunks of a version for the game's own updates, and its list, unsigned
    r2.py sign-update <variant> <version>                   signs those lists with ~/.machines-update-key: players get the update
    r2.py cors <origin>...                                  sets the bucket's CORS rules: GET and HEAD from those origins
    r2.py get-cors

The access comes from the environment (R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET,
R2_PUBLIC_URL), else from ~/.machines-r2 (lines NAME=value); the environment wins. Keys are never printed.

The bucket's layout:
    objects/<ab>/<sha256>          a sealed file, named by the SHA-256 of its sealed bytes; the standard and the
                                   experimental pack share every file they have alike (sealing is deterministic)
    packs/<variant>.json           the list the game reads (game/scripts/AssetDownload.cs), written last
    chunks/<ab>/<sha256>           pieces of the game's own files, gzip, for its updates (game/scripts/GameUpdate.cs)
    updates/<variant>-<system>.signed   the newest version's list, signed; as updates/pending/ until sign-update
    downloads/<variant>/<archive>  the game archives of the newest version, and latest.json, which the website reads
publish-pack uploads what is not there yet, then the list, then deletes every object no list in packs/ names any more.
publish-game uploads the archives, then latest.json, then deletes older files under downloads/<variant>/.
"""
import argparse
import base64
import concurrent.futures
import datetime
import gzip
import hashlib
import hmac
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

PUBLIC = "https://pub-2f3f79ee7a8b4cfd9f70c379510edfb6.r2.dev"
NAMES = ("R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET", "R2_PUBLIC_URL")
EMPTY = hashlib.sha256(b"").hexdigest()


def settings():
    """The access, from the environment first, then ~/.machines-r2 (CRLF or not)."""
    found = {}
    file = pathlib.Path.home() / ".machines-r2"
    if file.exists():
        for line in file.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                name, value = line.split("=", 1)
                found[name.strip()] = value.strip().strip('"')
    for name in NAMES:
        if os.environ.get(name):
            found[name] = os.environ[name].strip()
    missing = [name for name in NAMES[:4] if not found.get(name)]
    if missing:
        sys.exit("R2 access missing: " + ", ".join(missing) + " (environment or ~/.machines-r2)")
    if not found.get("R2_PUBLIC_URL"):
        found["R2_PUBLIC_URL"] = PUBLIC
    return found


class Bucket:
    def __init__(self, access):
        self.account = access["R2_ACCOUNT_ID"]
        self.key_id = access["R2_ACCESS_KEY_ID"]
        self.secret = access["R2_SECRET_ACCESS_KEY"]
        self.bucket = access["R2_BUCKET"]
        self.public = access["R2_PUBLIC_URL"].rstrip("/")
        self.host = f"{self.account}.r2.cloudflarestorage.com"

    def request(self, method, key="", query=None, body=b"", headers=None, tries=4):
        """One signed request; returns (status, headers, body). Retries what a network or the server lets fail."""
        query = query or {}
        path = "/" + self.bucket + ("/" + urllib.parse.quote(key, safe="/-_.~") if key else "")
        canonical_query = "&".join(f"{urllib.parse.quote(k, safe='-_.~')}={urllib.parse.quote(str(v), safe='-_.~')}"
                                   for k, v in sorted(query.items()))
        payload = hashlib.sha256(body).hexdigest() if body else EMPTY
        for attempt in range(tries):
            now = datetime.datetime.now(datetime.timezone.utc)
            stamp, day = now.strftime("%Y%m%dT%H%M%SZ"), now.strftime("%Y%m%d")
            sent = {"host": self.host, "x-amz-content-sha256": payload, "x-amz-date": stamp}
            for name, value in (headers or {}).items():
                sent[name.lower()] = value
            names = sorted(sent)
            canonical = "\n".join([method, path, canonical_query,
                                   "".join(f"{n}:{str(sent[n]).strip()}\n" for n in names),
                                   ";".join(names), payload])
            scope = f"{day}/auto/s3/aws4_request"
            to_sign = "\n".join(["AWS4-HMAC-SHA256", stamp, scope, hashlib.sha256(canonical.encode()).hexdigest()])
            signing = ("AWS4" + self.secret).encode()
            for part in (day, "auto", "s3", "aws4_request"):
                signing = hmac.new(signing, part.encode(), hashlib.sha256).digest()
            signature = hmac.new(signing, to_sign.encode(), hashlib.sha256).hexdigest()
            sent["authorization"] = (f"AWS4-HMAC-SHA256 Credential={self.key_id}/{scope}, "
                                     f"SignedHeaders={';'.join(names)}, Signature={signature}")
            url = f"https://{self.host}{path}" + (f"?{canonical_query}" if canonical_query else "")
            request = urllib.request.Request(url, data=body if method in ("PUT", "POST") else None, method=method,
                                             headers={n: v for n, v in sent.items() if n != "host"})
            try:
                with urllib.request.urlopen(request, timeout=300) as answer:
                    return answer.status, dict(answer.headers), answer.read()
            except urllib.error.HTTPError as error:
                text = error.read()
                if error.code < 500 or attempt == tries - 1:
                    return error.code, dict(error.headers), text
            except (urllib.error.URLError, TimeoutError, ConnectionError, OSError):
                if attempt == tries - 1:
                    raise
            time.sleep(2 ** attempt)
        raise RuntimeError("unreachable")

    def ok(self, answer, what):
        status, _, text = answer
        if status >= 300:
            sys.exit(f"{what}: HTTP {status} {text[:300].decode(errors='replace')}")
        return answer

    def list(self, prefix):
        """Every key under the prefix with its size (all pages)."""
        import xml.etree.ElementTree as tree
        found, token = {}, None
        while True:
            query = {"list-type": "2", "prefix": prefix, "max-keys": "1000"}
            if token:
                query["continuation-token"] = token
            _, _, text = self.ok(self.request("GET", query=query), f"list {prefix}")
            root = tree.fromstring(text)
            space = root.tag[: root.tag.index("}") + 1] if root.tag.startswith("{") else ""
            for item in root.findall(f"{space}Contents"):
                found[item.find(f"{space}Key").text] = int(item.find(f"{space}Size").text)
            if root.findtext(f"{space}IsTruncated") != "true":
                return found
            token = root.findtext(f"{space}NextContinuationToken")

    PART = 64 * 1024 * 1024

    def put(self, key, body, kind="application/octet-stream", extra=None):
        headers = {"content-type": kind}
        headers.update(extra or {})
        if len(body) > self.PART:
            return self.put_parts(key, body, headers)
        self.ok(self.request("PUT", key, body=body, headers=headers), f"upload {key}")

    def put_parts(self, key, body, headers):
        """A big file (a game archive) as a multipart upload of 64 MiB parts, each retried on its own: one PUT of a
        gigabyte over a home line runs into the socket's timeout and starts over from nothing."""
        import xml.etree.ElementTree as tree
        _, _, text = self.ok(self.request("POST", key, query={"uploads": ""}, headers=headers), f"start {key}")
        root = tree.fromstring(text)
        space = root.tag[: root.tag.index("}") + 1] if root.tag.startswith("{") else ""
        upload = root.findtext(f"{space}UploadId")
        tags = []
        try:
            for number, start in enumerate(range(0, len(body), self.PART), 1):
                _, answer, _ = self.ok(self.request("PUT", key, query={"partNumber": number, "uploadId": upload},
                                                    body=body[start:start + self.PART], tries=6),
                                       f"upload {key} part {number}")
                tags.append((number, next(v for n, v in answer.items() if n.lower() == "etag")))
                print(f"  {key}: {min(start + self.PART, len(body)) // (1024 * 1024)} of "
                      f"{len(body) // (1024 * 1024)} MiB", flush=True)
            done = "<CompleteMultipartUpload>" + "".join(
                f"<Part><PartNumber>{n}</PartNumber><ETag>{t}</ETag></Part>" for n, t in tags) + \
                "</CompleteMultipartUpload>"
            self.ok(self.request("POST", key, query={"uploadId": upload}, body=done.encode(),
                                 headers={"content-type": "application/xml"}), f"finish {key}")
        except BaseException:
            self.request("DELETE", key, query={"uploadId": upload}, tries=1)
            raise

    def get(self, key):
        status, _, text = self.request("GET", key)
        return text if status == 200 else None

    def delete(self, key):
        status, _, text = self.request("DELETE", key)
        if status not in (200, 204, 404):
            sys.exit(f"delete {key}: HTTP {status} {text[:200]!r}")


def megabytes(size):
    return f"{size / 1048576:,.1f} MiB"


def object_key(sha):
    return f"objects/{sha[:2]}/{sha}"


def publish_pack(bucket, variant, remote_file, pack_root, dry, objects_only=False):
    """Uploads the sealed files the bucket lacks, then the list, then deletes what no list names any more."""
    remote = json.loads(pathlib.Path(remote_file).read_text(encoding="utf-8"))
    if remote.get("variant") != variant:
        sys.exit(f"{remote_file} is the list of {remote.get('variant')}, not {variant}")
    roots = {"classic": pathlib.Path(pack_root) / variant / "classic", "original": pathlib.Path(pack_root) / "original"}
    wanted = {}
    for entry in remote["files"]:
        wanted.setdefault(entry["object"], (roots[entry["part"]] / entry["path"], entry["sealedSize"]))
    there = bucket.list("objects/")
    missing = [(sha, path, size) for sha, (path, size) in wanted.items()
               if there.get(object_key(sha)) != size]
    total = sum(size for _, _, size in missing)
    print(f"{variant}: {len(remote['files'])} files, {len(wanted)} objects, {megabytes(sum(s for _, s in wanted.values()))}; "
          f"on R2 already {len(wanted) - len(missing)}, to upload {len(missing)} ({megabytes(total)})")

    done = [0, 0]
    started = time.time()

    def upload(item):
        sha, path, size = item
        body = path.read_bytes()
        if len(body) != size or hashlib.sha256(body).hexdigest() != sha:
            raise SystemExit(f"{path} is not the sealed file the list names (seal the pack again)")
        bucket.put(object_key(sha), body)
        return size

    if not dry and missing:
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            for size in pool.map(upload, missing):
                done[0] += 1
                done[1] += size
                if done[0] % 200 == 0 or done[0] == len(missing):
                    rate = done[1] / max(time.time() - started, 0.001)
                    print(f"  uploaded {done[0]}/{len(missing)}, {megabytes(done[1])} ({megabytes(rate)}/s)", flush=True)

    if objects_only:
        # Ahead of a new game version: the list, which shows them to the games already out, comes with that version.
        print("objects only: the list is left as it is")
        return
    body = pathlib.Path(remote_file).read_bytes()
    current = bucket.get(f"packs/{variant}.json")
    if current is not None and json.loads(current).get("id") == remote["id"]:
        # The same files: the list stays as it is, so the games' check finds it unchanged.
        print(f"packs/{variant}.json lists the same files ({remote['id']}): left as it is")
    elif dry:
        print(f"dry run: would write packs/{variant}.json ({megabytes(len(body))})")
    else:
        # The list last: a half-finished upload never shows. no-cache, so the game's daily check sees a new one at once.
        bucket.put(f"packs/{variant}.json", body, "application/json", {"cache-control": "no-cache"})
        print(f"wrote packs/{variant}.json")

    # Garbage: objects no current list names. A variant without a list has no objects of its own.
    referenced = set(wanted)
    for key in bucket.list("packs/"):
        if key == f"packs/{variant}.json" or not key.endswith(".json"):
            continue
        other = bucket.get(key)
        if other is None:
            sys.exit(f"could not read {key}: nothing deleted")
        referenced.update(entry["object"] for entry in json.loads(other)["files"])
    there = bucket.list("objects/")
    garbage = [key for key in there if key.rsplit("/", 1)[-1] not in referenced]
    print(f"{'dry run: would delete' if dry else 'deleting'} {len(garbage)} objects no list names "
          f"({megabytes(sum(there[k] for k in garbage))})")
    if not dry:
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            list(pool.map(bucket.delete, garbage))
    left = {k: v for k, v in there.items() if k not in garbage}
    print(f"objects on R2: {len(left)}, {megabytes(sum(left.values()))}")


def publish_game(bucket, variant, version, commit, files, assets_size, dry):
    """Uploads the game archives, then latest.json, then deletes the older files of the variant."""
    prefix = f"downloads/{variant}/"
    entries = []
    for name in files:
        path = pathlib.Path(name)
        body = path.read_bytes()
        system = "linux" if path.name.endswith(".tar.gz") else "windows"
        entries.append({"os": system, "name": path.name, "url": f"{bucket.public}/{prefix}{path.name}",
                        "size": len(body), "sha256": hashlib.sha256(body).hexdigest()})
        if dry:
            print(f"dry run: would upload {prefix}{path.name} ({megabytes(len(body))})")
        else:
            kind = "application/zip" if path.suffix == ".zip" else "application/gzip"
            bucket.put(prefix + path.name, body, kind)
            print(f"uploaded {prefix}{path.name} ({megabytes(len(body))})")
    latest = {"version": version, "date": datetime.date.today().isoformat(), "commit": commit,
              "files": entries, "assetsSize": assets_size}
    body = json.dumps(latest, indent=1).encode()
    if dry:
        print(f"dry run: would write {prefix}latest.json:\n{body.decode()}")
    else:
        bucket.put(prefix + "latest.json", body, "application/json", {"cache-control": "no-cache"})
        print(f"wrote {prefix}latest.json")
    keep = {prefix + entry["name"] for entry in entries} | {prefix + "latest.json"}
    for key in bucket.list(prefix):
        if key not in keep:
            print(f"{'dry run: would delete' if dry else 'deleting'} {key}")
            if not dry:
                bucket.delete(key)


def chunk_key(sha):
    """GameUpdate.ChunkKey."""
    return f"chunks/{sha[:2]}/{sha}"


def publish_update(bucket, folder, dry):
    """
    What the game updates itself from (game/scripts/GameUpdate.cs): uploads the chunks of the version in the folder that
    the bucket lacks, then its list as updates/pending/<variant>-<system>.json. No game sees it before sign-update.
    """
    folder = pathlib.Path(folder)
    body = (folder / "game-files.json").read_bytes()
    release = json.loads(body)
    there = bucket.list("chunks/")
    missing, packed, whole = {}, 0, 0
    for file in release["files"]:
        at = 0
        for chunk in file["chunks"]:
            whole += chunk["packed"]
            if chunk_key(chunk["sha256"]) not in there and chunk["sha256"] not in missing:
                missing[chunk["sha256"]] = (folder / file["path"], at, chunk["size"])
                packed += chunk["packed"]
            at += chunk["size"]
    name = f"{release['variant']}-{release['system']}"
    print(f"{name} {release['version']}: {megabytes(whole)} in chunks, to upload {len(missing)} ({megabytes(packed)})")
    if dry:
        return

    def upload(item):
        sha, (path, at, size) = item
        with open(path, "rb") as file:
            file.seek(at)
            chunk = file.read(size)
        if hashlib.sha256(chunk).hexdigest().upper() != sha:
            raise SystemExit(f"{path} is not as its list has it")
        bucket.put(chunk_key(sha), gzip.compress(chunk, 6, mtime=0))

    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        list(pool.map(upload, missing.items()))
    bucket.put(f"updates/pending/{name}.json", body, "application/json", {"cache-control": "no-cache"})
    print(f"wrote updates/pending/{name}.json: sign it with tools/release/sign-update.sh once the assets and the relay are ready")


def sign_update(bucket, variant, version, key):
    """
    Signs the pending lists of a variant and puts them where the games look, then deletes the chunks no list names. The
    key never leaves this computer: whoever only has the bucket cannot give players a program.
    """
    signed = 0
    with tempfile.TemporaryDirectory() as work:
        for system in ("windows", "linux"):
            body = bucket.get(f"updates/pending/{variant}-{system}.json")
            if body is None or json.loads(body)["version"] != version:
                print(f"{variant} {system}: no pending list of {version}, left as it is")
                continue
            chunks = {chunk_key(chunk["sha256"]) for file in json.loads(body)["files"] for chunk in file["chunks"]}
            if lost := chunks - set(bucket.list("chunks/")):
                sys.exit(f"{variant} {system}: {len(lost)} chunks are not on the server")
            source, target = pathlib.Path(work) / "list.json", pathlib.Path(work) / "list.signed"
            source.write_bytes(body)
            tool = pathlib.Path(__file__).resolve().parents[1] / "update-list"
            subprocess.run(["dotnet", "run", "--project", str(tool), "-c", "Release", "--", "sign", str(key), str(source), str(target)], check=True)
            bucket.put(f"updates/{variant}-{system}.signed", target.read_bytes(), "application/octet-stream", {"cache-control": "no-cache"})
            print(f"wrote updates/{variant}-{system}.signed: the games offer {version} from now on")
            signed += 1
    if not signed:
        sys.exit("nothing signed")
    named = set()
    for key_ in bucket.list("updates/"):
        body = bucket.get(key_)
        if body is None:
            sys.exit(f"could not read {key_}: no chunks deleted")
        release = json.loads(body.split(b"\n", 1)[1] if key_.endswith(".signed") else body)
        named.update(chunk_key(chunk["sha256"]) for file in release["files"] for chunk in file["chunks"])
    there = bucket.list("chunks/")
    garbage = [key_ for key_ in there if key_ not in named]
    print(f"deleting {len(garbage)} chunks no list names ({megabytes(sum(there[k] for k in garbage))}); left {megabytes(sum(v for k, v in there.items() if k in named))}")
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        list(pool.map(bucket.delete, garbage))


def assets_size(bucket, variant):
    """What the game downloads at its first start: the sealed sizes of the variant's list (0 where there is none)."""
    if not bucket.public:
        return 0
    try:
        # r2.dev turns away Python's own User-Agent (403).
        request = urllib.request.Request(f"{bucket.public}/packs/{variant}.json", headers={"User-Agent": "MachinesRemake-release/1"})
        with urllib.request.urlopen(request, timeout=60) as answer:
            remote = json.loads(answer.read())
    except (urllib.error.URLError, ValueError):
        return 0
    seen, total = set(), 0
    for entry in remote["files"]:
        if entry["object"] not in seen:
            seen.add(entry["object"])
            total += entry["sealedSize"]
    return total


def cors(bucket, origins):
    rules = "".join(f"<AllowedOrigin>{origin}</AllowedOrigin>" for origin in origins)
    body = ("<CORSConfiguration><CORSRule>" + rules +
            "<AllowedMethod>GET</AllowedMethod><AllowedMethod>HEAD</AllowedMethod>"
            "<AllowedHeader>*</AllowedHeader><MaxAgeSeconds>3600</MaxAgeSeconds>"
            "</CORSRule></CORSConfiguration>").encode()
    md5 = base64.b64encode(hashlib.md5(body).digest()).decode()
    bucket.ok(bucket.request("PUT", query={"cors": ""}, body=body,
                             headers={"content-md5": md5, "content-type": "application/xml"}), "put cors")
    print("CORS set: GET, HEAD from " + ", ".join(origins))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    ls = commands.add_parser("ls")
    ls.add_argument("prefix", nargs="?", default="")
    pack = commands.add_parser("publish-pack")
    pack.add_argument("variant", choices=["standard", "experimental"])
    pack.add_argument("remote")
    pack.add_argument("pack_root")
    pack.add_argument("--dry-run", action="store_true")
    pack.add_argument("--objects-only", action="store_true")
    game = commands.add_parser("publish-game")
    game.add_argument("variant", choices=["standard", "experimental"])
    game.add_argument("version")
    game.add_argument("commit")
    game.add_argument("files", nargs="+")
    game.add_argument("--assets-size", type=int, default=None)
    game.add_argument("--dry-run", action="store_true")
    update = commands.add_parser("publish-update")
    update.add_argument("folder")
    update.add_argument("--dry-run", action="store_true")
    sign = commands.add_parser("sign-update")
    sign.add_argument("variant", choices=["standard", "experimental"])
    sign.add_argument("version")
    sign.add_argument("--key", default=str(pathlib.Path.home() / ".machines-update-key"))
    origins = commands.add_parser("cors")
    origins.add_argument("origins", nargs="+")
    commands.add_parser("get-cors")
    args = parser.parse_args()
    sys.stdout.reconfigure(line_buffering=True)
    bucket = Bucket(settings())
    if args.command == "ls":
        found = bucket.list(args.prefix)
        for key, size in sorted(found.items()):
            print(f"{size:>12}  {key}")
        print(f"{len(found)} keys, {megabytes(sum(found.values()))}")
    elif args.command == "publish-pack":
        publish_pack(bucket, args.variant, args.remote, args.pack_root, args.dry_run, args.objects_only)
    elif args.command == "publish-game":
        size = args.assets_size if args.assets_size is not None else assets_size(bucket, args.variant)
        publish_game(bucket, args.variant, args.version, args.commit, args.files, size, args.dry_run)
    elif args.command == "publish-update":
        publish_update(bucket, args.folder, args.dry_run)
    elif args.command == "sign-update":
        sign_update(bucket, args.variant, args.version, args.key)
    elif args.command == "cors":
        cors(bucket, args.origins)
    elif args.command == "get-cors":
        status, _, text = bucket.request("GET", query={"cors": ""})
        print(status, text.decode(errors="replace"))


if __name__ == "__main__":
    main()
