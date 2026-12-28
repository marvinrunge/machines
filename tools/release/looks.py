"""Says of every file in a variant's list which looks need it, so that the game downloads only the look the player chose
(user 2026-12-26: "Lass den Spieler entscheiden ob original, overhauled oder HD und lade entsprechend nur was benötigt ist").
  looks.py <classic> <list.json> [<other list.json> to write]
Writes "looks" to each file: 1 original, 2 overhauled, 4 HD, added up; 0 for what no look needs (an enlarged picture whose
compressed copy is there). A file without "looks" is needed by all; games up to 0.9.6 do not know the field and load everything.
Run by seal-pack.sh for the standard variant; the experimental one has the story, which needs the remake's files in any look."""
import json, os, re, sys

CLASSIC, LIST = sys.argv[1], sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else LIST
ORIGINAL, OVERHAULED, HD = 1, 2, 4
REMADE, ALL = OVERHAULED | HD, 7
RACES = ("red", "blue", "green", "yellow")

data = json.load(open(LIST, encoding="utf-8"))
there = {f["path"].lower() for f in data["files"] if f["part"] == "classic"}
TEXTURE = re.compile(r'"texture"\s*:\s*"([^"]+)"', re.I)


def textures(path):
    """The original's pictures a model names, as the enlarged ones are called."""
    file = os.path.join(CLASSIC, path)
    if not os.path.exists(file):
        return set()
    return {re.sub(r"\.bmp$", "", t.replace("\\\\", "/").replace("\\", "/").lower()) for t in TEXTURE.findall(open(file, encoding="utf-8").read())}


def shown_in_hd(race, name):
    """The file that shows a machine in the HD look (ClassicAssets.ModelPath)."""
    for path in (f"built/models/{race}/{name}", f"built/models/red/{name}"):
        if path in there:
            return path
    return f"remake/models/{race}/{name}" if f"remake/models/{race}/{name}" in there else None


names = {(race, p.split("/")[-1]) for race in RACES for p in there if p.startswith((f"models/{race}/", f"remake/models/{race}/", f"wired/models/{race}/"))}
hd_models = {path for race, name in names if (path := shown_in_hd(race, name))} | {p for p in there if p.startswith("built/models/")}
remade_models = {p for p in there if p.startswith("remake/models/")}
own = {p for p in there if p.startswith(("wired/", "remake/fx/")) and p.endswith(".json")}
in_hd = set().union(*(textures(p) for p in hd_models | own))
only_overhauled = set().union(*(textures(p) for p in remade_models)) - in_hd


def looks(part, path):
    p = path.lower()
    if part != "classic":
        return ALL
    if p.startswith("hd/"):
        if p.endswith(".png") and p + ".dds" in there:
            return 0
        base = re.sub(r"(_[nrm])?\.png(\.dds)?$", "", p[3:])
        # Drawn again for the HD look (HdTextures.Redrawn): only the overhauled one still shows the enlarged picture.
        if f"redraw/{base}.png" in there:
            return OVERHAULED
        return OVERHAULED if base in only_overhauled else REMADE
    if p.startswith("redraw/"):
        return 0 if p.endswith(".png") and p + ".dds" in there else HD
    if p.startswith(("meshy/", "built/")):
        return ALL if p.endswith("race-colours.json") else HD
    if p.startswith("remake/models/"):
        return REMADE if p in hd_models else OVERHAULED
    if p.startswith(("remake/", "films/", "minimaps/")):
        return REMADE
    return ALL


sizes = {ORIGINAL: 0, OVERHAULED: 0, HD: 0}
seen = {look: set() for look in sizes}
unneeded = 0
for f in data["files"]:
    f["looks"] = looks(f["part"], f["path"])
    unneeded += f["sealedSize"] * (f["looks"] == 0)
    for look in sizes:
        if f["looks"] & look and f["object"] not in seen[look]:
            seen[look].add(f["object"])
            sizes[look] += f["sealedSize"]
json.dump(data, open(OUT, "w", encoding="utf-8", newline=""), ensure_ascii=False, separators=(",", ":"))
print("looks: original %.0f MB, overhauled %.0f MB, HD %.0f MB; no look needs %.0f MB" % (*(sizes[l] / 1e6 for l in sizes), unneeded / 1e6))
