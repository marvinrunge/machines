"""Packs a release folder into downloads that each stay under GitHub's limit for a release asset (2 GiB).

    package_parts.py <folder> <name> <windows|linux> [--limit-mb 1900] [--out <dir>]

<name>-game.zip (or .tar.gz on Linux) holds everything but the asset pack; <name>-assets-1.zip, -assets-2 ... hold the
files of pack/, split by whole files, each archive under the limit. Every archive has the folder's own name at its
top, so extracting all of them into one place gives the one folder; none needs another to open (no multi-volume
archives: Windows' Explorer opens each zip). Each carries README-PARTS.txt, which says so and lists the parts. On Linux
the programs keep their execute bit (Machines.x86_64, Machines.Relay, createdump, scripts). The archives' names are
printed, one a line, last.
"""
import argparse
import io
import os
import sys
import tarfile
import time
import zipfile

EXECUTABLE = {"Machines.x86_64", "Machines.Relay", "createdump"}


def files_of(folder):
    """Every file under folder, as (path relative with forward slashes, full path), in a fixed order."""
    found = []
    for directory, folders, names in os.walk(folder):
        folders.sort()
        for name in sorted(names):
            full = os.path.join(directory, name)
            found.append((os.path.relpath(full, folder).replace(os.sep, "/"), full))
    return found


def split(entries, limit):
    """The pack's files in groups, in order, each group's bytes (with room for the archive's own) under limit."""
    groups, group, size = [], [], 0
    for relative, full in entries:
        length = os.path.getsize(full) + 512 + len(relative)
        if length > limit:
            sys.exit(f"{relative} alone is larger than the limit of {limit} bytes")
        if group and size + length > limit:
            groups.append(group)
            group, size = [], 0
        group.append((relative, full))
        size += length
    if group:
        groups.append(group)
    return groups


def note(top, name, parts, system):
    how = ("Extract all of them into the same folder (in Explorer: right click, Extract All, the same target each time)."
           if system == "windows" else
           "Extract all of them into the same folder: for f in " + name + "-*.tar.gz; do tar xzf \"$f\"; done")
    lines = [f"{top}", "", f"This download comes in {len(parts)} parts:"] + [f"  {part}" for part in parts] + [
        "", "Download every part and " + how[0].lower() + how[1:],
        "They make one folder, " + top + ", with the game and its locked assets (the pack folder).",
        "Then see README.txt in it: the game starts only with your Machines CD 1 in a drive or its disc image mounted.", ""]
    return ("\r\n" if system == "windows" else "\n").join(lines).encode("utf-8")


def write_zip(path, top, entries, readme, compress):
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED if compress else zipfile.ZIP_STORED, allowZip64=True, compresslevel=6) as archive:
        archive.writestr(zipfile.ZipInfo(f"{top}/README-PARTS.txt", time.localtime()[:6]), readme, zipfile.ZIP_DEFLATED)
        for relative, full in entries:
            archive.write(full, f"{top}/{relative}")


def write_tar(path, top, entries, readme, compress):
    def mode(info):
        name = info.name.rsplit("/", 1)[-1]
        info.uid = info.gid = 0
        info.uname = info.gname = ""
        if info.isdir() or name in EXECUTABLE or name.endswith(".sh"):
            info.mode = 0o755
        else:
            info.mode = 0o644
        return info

    with tarfile.open(path, "w:gz", compresslevel=6 if compress else 1) as archive:
        info = tarfile.TarInfo(f"{top}/README-PARTS.txt")
        info.size, info.mtime, info.mode = len(readme), int(time.time()), 0o644
        archive.addfile(info, io.BytesIO(readme))
        for relative, full in entries:
            archive.add(full, f"{top}/{relative}", recursive=False, filter=mode)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder")
    parser.add_argument("name")
    parser.add_argument("system", choices=["windows", "linux"])
    parser.add_argument("--limit-mb", type=int, default=1900)
    parser.add_argument("--out")
    args = parser.parse_args()
    folder = os.path.abspath(args.folder)
    top = os.path.basename(folder)
    out = os.path.abspath(args.out or os.path.dirname(folder))
    limit = args.limit_mb * 1024 * 1024
    ending = ".zip" if args.system == "windows" else ".tar.gz"

    entries = files_of(folder)
    game = [entry for entry in entries if not entry[0].startswith("pack/")]
    pack = [entry for entry in entries if entry[0].startswith("pack/")]
    groups = split(pack, limit)
    names = [f"{args.name}-game{ending}"] + [f"{args.name}-assets-{i + 1}{ending}" for i in range(len(groups))]
    readme = note(top, args.name, names, args.system)
    write = write_zip if args.system == "windows" else write_tar

    for name in names:
        target = os.path.join(out, name)
        if os.path.exists(target):
            os.remove(target)
    # The game compresses; the pack's sealed files do not, so they are only stored.
    write(os.path.join(out, names[0]), top, game, readme, compress=True)
    for name, group in zip(names[1:], groups):
        write(os.path.join(out, name), top, group, readme, compress=False)
    for name in names:
        size = os.path.getsize(os.path.join(out, name))
        if size >= 2 * 1024 ** 3:
            sys.exit(f"{name} is {size} bytes, over GitHub's 2 GiB")
        print(f"{size / 1048576:9.1f} MiB  {name}", file=sys.stderr)
    for name in names:
        print(os.path.join(out, name))


if __name__ == "__main__":
    main()
