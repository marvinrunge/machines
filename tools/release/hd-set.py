"""The HD models as the download carries them: only what the game reads, in the size it reads it.

    hd-set.py <classic folder> <target folder>

classic/meshy holds every picture ever made for the remade machines (13 GB on 2026-12-26); the running game needs about a
tenth of it. This lists what the models in classic/built/models/red name (every race is mixed from the red one,
game/scripts/LackShader.cs) and writes it as <target>/built and <target>/meshy:

  built/models/red, built/objects (the maps' things), built/icons, built/panel-icons and built's own small files, as they are
  every map as <picture>.dds.gz: the compressed texture the game made beside it, without the mipmaps the game leaves out
  (ClassicAssets.MakeLack reads some maps at 1024), packed. The game reads it where the picture itself is not there
  (ClassicAssets.LoadPng).

Only what changed is written again, what is no longer named is deleted, and the same input gives the same bytes.
"""
import concurrent.futures
import gzip
import json
import os
import pathlib
import struct
import sys

LARGE = 1024  # ClassicAssets.MakeLack: maske, orm and emission of the mixed paint
MAPS = ("lack", "maske", "fest", "albedo", "normal", "orm", "emission")
RACES = ("blue", "green", "yellow")


def maps_of(node):
    """Every object of a model that names maps."""
    if isinstance(node, dict):
        if isinstance(node.get("albedo"), str) or isinstance(node.get("lack"), str):
            yield node
        for value in node.values():
            yield from maps_of(value)
    elif isinstance(node, list) and node and isinstance(node[0], (dict, list)):
        for value in node:
            yield from maps_of(value)


def needed(classic):
    """The pictures the models name, each with the longest side the game reads (0: whole)."""
    sides, lacking = {}, set()

    def want(path, side):
        if not (classic / path).is_file():
            lacking.add(path)
        else:
            sides[path] = 0 if side == 0 or sides.get(path, side) == 0 else side

    for file in sorted([*(classic / "built/models/red").glob("*.json"), *(classic / "built/objects").glob("*.json")]):
        for maps in maps_of(json.loads(file.read_text(encoding="utf-8"))):
            mixed = all(isinstance(maps.get(key), str) for key in ("lack", "maske", "fest"))
            for key in MAPS:
                path = maps.get(key)
                # The painted picture is only for the parts the shader does not mix.
                if not isinstance(path, str) or not path or mixed and key == "albedo":
                    continue
                side = LARGE if mixed and key in ("maske", "orm", "emission") else 0
                want(path, side)
                folder, name = path.rsplit("/", 1)
                stem = name.rsplit(".", 1)[0]
                if stem in ("albedo", "emission"):
                    for race in RACES:
                        for end in (".jpg", ".png"):
                            if (classic / f"{folder}/{stem}-{race}{end}").is_file():
                                want(f"{folder}/{stem}-{race}{end}", side)
                                break
    if lacking:
        sys.exit("the models name pictures that are not there:\n  " + "\n  ".join(sorted(lacking)))
    return sides


def smaller(dds, side):
    """The texture without its largest mipmaps, until its longer side is no more than asked for."""
    head = 148 if dds[84:88] == b"DX10" else 128
    height, width = struct.unpack_from("<II", dds, 12)
    levels = struct.unpack_from("<I", dds, 28)[0]
    block = 8 if dds[84:88] in (b"DXT1", b"ATI1", b"BC4U") else 16
    at = head
    while side and max(height, width) > side and levels > 1:
        at += max(1, (width + 3) // 4) * max(1, (height + 3) // 4) * block
        height, width, levels = max(1, height // 2), max(1, width // 2), levels - 1
    header = bytearray(dds[:head])
    struct.pack_into("<III", header, 12, height, width, max(1, (width + 3) // 4) * max(1, (height + 3) // 4) * block)
    struct.pack_into("<I", header, 28, levels)
    return bytes(header) + dds[at:]


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    classic, target = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    sides, wanted, jobs = needed(classic), set(), []
    stale = [p for p in sides if not (classic / f"{p}.dds").is_file() or (classic / f"{p}.dds").stat().st_mtime < (classic / p).stat().st_mtime]
    if stale:
        sys.exit("no compressed texture, or an old one, beside these (show them once in the game, in HD):\n  " + "\n  ".join(stale))
    for path, side in sides.items():
        jobs.append((classic / f"{path}.dds", f"{path}.dds.gz", side))
    for folder in ("built/models/red", "built/objects", "built/icons", "built/panel-icons"):
        for file in sorted((classic / folder).rglob("*")):
            if file.is_file():
                jobs.append((file, file.relative_to(classic).as_posix(), None))
    # The emblems' sheet as it is: the game measures the picture itself (game/scripts/Emblems.cs).
    for file in ("built/emblems.json", "built/emblems.png", "built/emblems.png.dds", "built/race-colours.json"):
        jobs.append((classic / file, file, None))

    def write(job):
        source, name, side = job
        out, made = target / name, source.stat().st_mtime
        if not out.is_file() or abs(out.stat().st_mtime - made) > 1:
            out.parent.mkdir(parents=True, exist_ok=True)
            data = source.read_bytes()
            out.write_bytes(data if side is None else gzip.compress(smaller(data, side), 6, mtime=0))
            os.utime(out, (made, made))
        return out.stat().st_size

    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        sizes = list(pool.map(write, jobs))
    wanted = {name for _, name, _ in jobs}
    gone = [f for f in target.rglob("*") if f.is_file() and f.relative_to(target).as_posix() not in wanted]
    for file in gone:
        file.unlink()
    print(f"{len(jobs)} files, {sum(sizes) / 2**20:.0f} MiB ({len(sides)} maps), {len(gone)} old ones deleted")


main()
