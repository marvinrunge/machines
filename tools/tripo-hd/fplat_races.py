"""The eye box of a built model in each race's own colours: race_built.py copies the red model's eye box (an original
part, coloured per race by its material and texture, not by a map), so its parts take diffuse, ambient, emissive and
texture back from classic/models/<race>/<id>.json, part by part.
    python fplat_races.py <classic> <id> [...]"""
import json, os, sys

classic, ids = sys.argv[1], sys.argv[2:]
for id in ids:
    for race in ("blue", "green", "yellow"):
        built_path = os.path.join(classic, "built", "models", race, id + ".json")
        built = json.load(open(built_path))
        orig = json.load(open(os.path.join(classic, "models", race, id + ".json")))
        on = next(n for n in orig["rig"]["nodes"] if n["name"] == "fplat")
        bn = next(n for n in built["rig"]["nodes"] if n["name"] == "fplat")
        if len(on["parts"]) != len(bn["parts"]):
            print(id, race, "eye box parts differ, left as it is"); continue
        for b, o in zip(bn["parts"], on["parts"]):
            for k in ("diffuse", "ambient", "emissive", "texture"):
                if k in o:
                    b[k] = o[k]
        json.dump(built, open(built_path, "w"), separators=(",", ":"))
        print(id, race, "eye box", [p.get("texture", "")[-14:] for p in bn["parts"]])
