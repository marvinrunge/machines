"""Writes the website's showcase from the pictures of game/scenes/ShowcaseStudio.tscn:

    python tools/release/showcase.py <folder with the pictures> [<another folder> ...]

Each model's sheet and card go to site/machines/<id>.webp and <id>-card.webp, and site/machines.json names them in English
and German. Loadouts of one machine and level are one entry. Names come from the game (Studio.Names, WiredMachines, de.po).
"""
import json
import os
import re
import shutil
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
hd = __import__("hd-models")

WORDS = {"Multi Launcher": "Mehrfachwerfer", "Heavy Bolter": "Schwerer Bolter", "Plasma Cannon": "Plasmakanone",
         "Auto Cannon": "Autokanone", "Flame Thrower": "Flammenwerfer", "Light Sting": "Lichtstachel", "Metal Sting": "Metallstachel",
         "Large Missile": "Große Rakete", "Nuclear Missile": "Atomrakete", "Pulse Rifle": "Impulsgewehr", "Pulse Cannon": "Impulskanone",
         "Plasma Rifle": "Plasmagewehr", "Electric Charge": "Elektroladung", "Bee Bomb": "Bienenbombe", "Treachery": "Verrat",
         "Gorilla Punch": "Gorilla-Schlag", "Ion Orbital Cannon": "Orbitale Ionenkanone",
         "Supercharge Advanced": "Supercharge", "Supercharge Super": "Supercharge"}
BUILDINGS = ("FACTORY", "HARDWARE_LAB", "SMELTER", "MINE", "GARRISON", "BEACON", "POD", "MISSILE_EMPLACEMENT")
# The rows of the page, top to bottom.
GROUPS = ("fighters", "command", "workers", "scouts", "bases", "towers")
TYPES = {"AGGRESSOR": "fighters", "ADMINISTRATOR": "command", "CONSTRUCTOR": "workers", "TECHNICIAN": "workers",
         "RESOURCE_CARRIER": "workers", "APC": "scouts", "GEO_LOCATOR": "scouts", "SPY_LOCATOR": "scouts", "MISSILE_EMPLACEMENT": "towers"}


def wired():
    source = open(os.path.join(REPO, "sim", "Machines.Sim", "Survival", "WiredMachines.cs"), encoding="utf-8").read()
    return {f'{kind.replace(" ", "_")}#{level}': name
            for kind, level, name in re.findall(r'new\("([A-Z_ ]+)", (\d),.*"([^"]+)"\)', source)}


def main():
    out = os.path.join(REPO, "site", "machines")
    os.makedirs(out, exist_ok=True)
    table, de, own = hd.names(), hd.german(), wired()
    found = {}
    for folder in sys.argv[1:]:
        for file in os.listdir(folder):
            if file.endswith(".webp"):
                shutil.copyfile(os.path.join(folder, file), os.path.join(out, file))
                if not file.endswith("-card.webp"):
                    found[file[:-5]] = True
    entries = {}
    for model in sorted(found):
        kind, level, rest = re.match(r"^([A-Z_]+?)_(\d)(?:_(.+))?$", model).groups()
        parts = re.match(r"^(?:(?!(?:LRT|LR|L|R|T)_)(LAB_TECH|TECH_BOY|BRAIN_BOX|[A-Z]+)(?:_|$))?(.*)$", rest or "")
        sub, loadout = parts.group(1), parts.group(2)
        # The Manta is the Reaper line's last, under a subtype of its own.
        sub = "ASSASSIN" if sub == "MANTA" else sub
        special = own.get(f"{kind}_{sub}#{level}" if sub else f"{kind}#{level}")
        plain = table.get(f"{kind}_{sub}") or table.get(sub or "") or table.get(kind) or (sub or kind).replace("_", " ").title()
        if special == f"{plain} {level}":
            special = None
        if "NINJA_PROTO" in model:
            special, loadout, sub = "Old walker", "", "PROTO"
        if sub == "BUNKER":
            special, loadout = "Bunker", ""
        weapons = hd.weapon(loadout).replace("Wasp ", "")
        weapons_de = weapons
        for word in sorted(WORDS, key=len, reverse=True):
            weapons_de = weapons_de.replace(word, WORDS[word])
        weapons = re.sub("Supercharge (Advanced|Super)", "Supercharge", weapons)
        # A turret is told from the next by its weapon alone.
        key = model if kind == "MISSILE_EMPLACEMENT" else f"{kind}#{level}#{sub}"
        entry = entries.setdefault(key, {
            "name": special or f"{plain} {level}", "name_de": de.get(special, special) if special else f"{de.get(plain, plain)} {level}",
            "line": plain if special and sub not in ("PROTO", "BUNKER") else "",
            "line_de": de.get(plain, plain) if special and sub not in ("PROTO", "BUNKER") else "",
            "group": TYPES.get(kind, "bases"), "sort": [plain, int(level)], "models": []})
        entry["models"].append({"id": model, "weapons": weapons, "weapons_de": weapons_de})
    ordered = sorted(entries.values(), key=lambda e: (GROUPS.index(e["group"]), e["sort"], e["name"]))
    for entry in ordered:
        del entry["sort"]
    with open(os.path.join(REPO, "site", "machines.json"), "w", encoding="utf-8", newline="\n") as file:
        json.dump({"turns": 24, "across": 6, "entries": ordered}, file, ensure_ascii=False, indent=1)
        file.write("\n")
    for entry in ordered:
        print(entry["group"], "|", entry["name"], "|", entry["name_de"], "|", entry["line"], "|", "; ".join(m["weapons_de"] for m in entry["models"]))


if __name__ == "__main__":
    main()
