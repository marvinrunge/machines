"""The other races of a remade machine in classic/built (the Tripo route), from its red export: every fitted part whose
colour map has a race version beside it (albedo-<race>.jpg, painted by tools/race-recolour.ps1) takes it, its glow too, and the
cut-out emblem decal (decal_plate.py with meshy/textures/wappen/<name>1_bt.bmp) takes that race's emblem, numbered
1 to 4 for red, blue, green and yellow as logos.dat numbers them. Everything else (bolter, tyres, the eyes) stays.
    python race_built.py <classic folder> <id> [...]"""
import json, os, re, sys

classic, ids = sys.argv[1], sys.argv[2:]
RACES = {"blue": 2, "green": 3, "yellow": 4}


def swapped(part, race, number):
    part = dict(part)
    if part.get("maps"):
        maps = dict(part["maps"])
        base, _ = os.path.splitext(maps["albedo"])
        own = f"{base}-{race}.jpg"
        if not maps["albedo"].startswith("remake/") and os.path.exists(os.path.join(classic, own)):
            maps["albedo"] = own
            part["maps"] = maps
        # A light in the race's colour (the Treachery's crystal): emission-<race>.png beside the red one.
        glow = "{0}-{2}{1}".format(*os.path.splitext(maps.get("emission", "")), race)
        if maps.get("emission") and os.path.exists(os.path.join(classic, glow)):
            maps["emission"] = glow
            part["maps"] = maps
    if part.get("texture", "").startswith("meshy/textures/wappen/"):
        part["texture"] = re.sub(r"1(_bt\.bmp)$", rf"{number}\1", part["texture"])
    return part


for model_id in ids:
    red = json.load(open(os.path.join(classic, "built", "models", "red", model_id + ".json")))
    for race, number in RACES.items():
        model = json.loads(json.dumps(red))
        for node in model["rig"]["nodes"]:
            node["parts"] = [swapped(p, race, number) for p in node["parts"]]
        model["parts"] = [swapped(p, race, number) for p in model["parts"]]
        # Spinners painted with a fitted part's map (spin_paint.py) take its race version too.
        for spinner in [s for owner in [model, *model["rig"]["nodes"]] for s in owner.get("spinners", [])]:
            own = "{0}-{2}{1}".format(*os.path.splitext(spinner["texture"]), race)
            if spinner["texture"].startswith("meshy/textures/") and os.path.exists(os.path.join(classic, own)):
                spinner["texture"] = own
        folder = os.path.join(classic, "built", "models", race)
        os.makedirs(folder, exist_ok=True)
        json.dump(model, open(os.path.join(folder, model_id + ".json"), "w"), separators=(",", ":"))
        shown = sorted({p["maps"]["albedo"] for p in model["parts"] if p.get("maps") and race in p["maps"]["albedo"]}
                       | {p["texture"] for p in model["parts"] if "wappen" in p.get("texture", "")})
        print(model_id, race, shown)
