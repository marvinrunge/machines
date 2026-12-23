"""paint_skirts.py's second half only (copied 2026-12-21): the side plates get skirts-co256's finished maps and the UVs laid
over the track's side view. The texture folder is NOT written again (it is shared, all races done).
    python skirts_uv.py <classic> <id> <texture name>     (Blender's Python: numpy)"""
import json, os, sys
import numpy as np
classic, model_id, name = sys.argv[1:4]
SIZE = (1024, 512); PAD = 12; W, H = SIZE
path = os.path.join(classic, "built", "models", "red", model_id + ".json")
model = json.load(open(path))
source = json.load(open(os.path.join(classic, "remake", "models", "red", model_id + ".json")))
old = {n["name"]: n for n in source["rig"]["nodes"]}
rest = 0  # where the node's parts stand in the rest pose's list, which holds all nodes' parts in order
for node in model["rig"]["nodes"]:
    count = len(node["parts"])
    if node["name"].endswith("_trs"):
        track = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for n in (node["name"], node["name"].replace("trs", "trx"))
                                for p in old[n]["parts"]])
        lo, hi = track.min(0), track.max(0)
        for k, part in enumerate(node["parts"]):
            p = np.array(part["positions"]).reshape(-1, 3)
            u = (PAD + (hi[0] - p[:, 0]) / (hi[0] - lo[0]) * (W - 2 * PAD)) / W
            v = (PAD + (hi[2] - p[:, 2]) / (hi[2] - lo[2]) * (H - 2 * PAD)) / H
            uvs = np.round(np.stack([u, v], 1), 6).ravel().tolist()
            for q in (part, model["parts"][rest + k]):
                q.update(texture="", diffuse=[1, 1, 1, 1], ambient=[1, 1, 1], emissive=[0, 0, 0], uvs=uvs,
                         maps={m: f"meshy/textures/{name}/{m}.png" for m in ("albedo", "normal", "orm")})
        top = track[track[:, 2].argmax()]
        print(f"{node['name']}: {count} part(s), highest point {(hi[0] - top[0]) / (hi[0] - lo[0]):.2f} from the front")
    rest += count
assert rest == len(model["parts"]), "the rest pose does not hold the nodes' parts in order; run belt_overhauled.py first"
json.dump(model, open(path, "w"), separators=(",", ":"))
print("written", path)
