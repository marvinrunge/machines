"""Writes site/hd-models.json, the website's list of which machines and buildings have an HD model yet.

    uv run --no-project python tools/release/hd-models.py [--classic <folder>] [--models <models.txt>] [--out <file>]

Every machine and building the game exports (classic/models.txt, one line each: MACHINE or CONSTRUCTION, type, level,
subtype, weapons) is looked up in the HD models of the checkout: classic/built (what the HD look shows, by the model's
file name in any race's folder) and classic/meshy (the Meshy remakes, which no look shows by itself; listed apart).
Names are the game's own (the table Names in game/scripts/Studio.cs, German from game/lang/de.po where it has them);
loadouts of the same machine and level are one entry. Run it in the checkout the experimental download is built from
(the story branch), since its classic/built is that download's. classic/models.txt comes from the import (git-ignored):
by default the checkout's, else the main checkout's this worktree belongs to.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RACES = ("red", "blue", "green", "yellow")


def main_checkout():
    common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=REPO,
                            capture_output=True, text=True).stdout.strip()
    return os.path.dirname(common) if common.endswith(".git") else REPO


def names():
    """The names the game shows for types and subtypes (Studio.Names)."""
    source = open(os.path.join(REPO, "game", "scripts", "Studio.cs"), encoding="utf-8").read()
    table = source[source.index("Names = new()"):]
    table = table[:table.index("};")]
    return dict(re.findall(r'\["([A-Z_]+)"\] = "([^"]+)"', table))


def german():
    """msgid to msgstr of game/lang/de.po, for the one-line entries."""
    text = open(os.path.join(REPO, "game", "lang", "de.po"), encoding="utf-8").read()
    return {key: value for key, value in re.findall(r'^msgid "(.*)"\r?\nmsgstr "(.*)"', text, re.M) if value}


def weapon(loadout):
    """A loadout such as LR_HEAVY_BOLTER1_X2 or L_PULSE_RIFLE_R_SUPERCHARGE_ADVANCED, readable."""
    if not loadout:
        return ""
    parts = [p for p in re.split(r"(?:^|_)(?:LRT|LR|L|R|T)_", loadout) if p]
    readable = []
    for part in parts:
        count = re.search(r"_X(\d)$", part)
        part = re.sub(r"_X\d$", "", part)
        part = re.sub(r"(?<=[A-Z])\d+$", "", part)
        text = " ".join(word.capitalize() for word in part.split("_"))
        readable.append(text + (f" ×{count.group(1)}" if count else ""))
    return " + ".join(readable)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--classic", default=os.path.join(REPO, "classic"))
    parser.add_argument("--models")
    parser.add_argument("--out", default=os.path.join(REPO, "site", "hd-models.json"))
    args = parser.parse_args()
    models = args.models or next((p for p in (os.path.join(args.classic, "models.txt"),
                                              os.path.join(main_checkout(), "classic", "models.txt")) if os.path.isfile(p)), None)
    if models is None:
        sys.exit("no classic/models.txt (it comes from the import): give --models")

    def ids(folder):
        found = set()
        for race in RACES:
            place = os.path.join(args.classic, folder, "models", race)
            if os.path.isdir(place):
                found.update(os.path.splitext(name)[0] for name in os.listdir(place) if name.endswith(".json"))
        return found

    built, meshy = ids("built"), ids("meshy")
    table, de = names(), german()
    groups = {}
    for line in open(models, encoding="utf-8"):
        words = line.split()
        if len(words) < 3 or words[0] not in ("MACHINE", "CONSTRUCTION"):
            continue
        kind, type_, level = words[0], words[1], words[2]
        rest = words[3:]
        subtype = rest[0] if rest and not re.match(r"^(LRT|LR|L|R|T)_", rest[0]) else None
        loadout = rest[1] if subtype and len(rest) > 1 else (rest[0] if rest and not subtype else None)
        model = "_".join([type_, level] + rest)
        name = (table.get(f"{type_}_{subtype}") or table.get(subtype or "") or table.get(type_)
                or " ".join(w.capitalize() for w in (subtype or type_).split("_")))
        key = (name, int(level))
        group = groups.setdefault(key, {
            "name": f"{name} {level}", "name_de": f"{de.get(name, name)} {level}",
            "kind": "machine" if kind == "MACHINE" else "building", "level": int(level), "models": []})
        group["models"].append({"id": model, "weapons": weapon(loadout), "hd": model in built, "meshy": model in meshy})

    entries = []
    for group in groups.values():
        made = sum(model["hd"] for model in group["models"])
        group["hd"] = "all" if made == len(group["models"]) else "some" if made else "none"
        entries.append(group)
    entries.sort(key=lambda g: (g["kind"] != "machine", g["name"].rsplit(" ", 1)[0], g["level"]))
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    branch = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
    result = {
        "generated": datetime.date.today().isoformat(),
        "source": f"{branch} {commit}",
        "rule": "hd: the HD look shows a model from classic/built; machines without one show their overhauled model. "
                "meshy: a Meshy remake exists (no look shows it by itself).",
        "count": {"with": sum(g["hd"] != "none" for g in entries), "all": len(entries)},
        "entries": entries,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, ensure_ascii=False, indent=1)
        out.write("\n")
    print(f"{args.out}: {result['count']['with']} of {result['count']['all']} with an HD model ({len(built)} built models, {len(meshy)} Meshy)")


if __name__ == "__main__":
    main()
