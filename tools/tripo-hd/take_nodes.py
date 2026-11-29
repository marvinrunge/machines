"""Gives nodes of a built HD export (classic/built/models/red/<id>.json) the parts of another export of the same rig,
e.g. the Meshy export's tracks (belts that scroll, side plates) on the Grunt 2 made from the Overhauled mesh; the
rig entries named after "--rig" (e.g. tracks: the belts' repeats per metre) come along. The rest-pose parts are rebuilt.
Rerun race_built.py after it.
    python take_nodes.py <classic> <id> <source export.json> <node> [...] [--rig <key> ...]"""
import json, os, sys
import numpy as np

classic, model_id, source_path = sys.argv[1:4]
rest_args = sys.argv[4:]
names = rest_args[:rest_args.index("--rig")] if "--rig" in rest_args else rest_args
rig_keys = rest_args[rest_args.index("--rig") + 1:] if "--rig" in rest_args else []
path = os.path.join(classic, "built", "models", "red", model_id + ".json")
model = json.load(open(path))
source = json.load(open(source_path))
nodes = model["rig"]["nodes"]
for name in names:
    s = next(n for n in source["rig"]["nodes"] if n["name"] == name)
    n = next(n for n in nodes if n["name"] == name)
    n["parts"] = json.loads(json.dumps(s["parts"]))
    print(f"{name}: {len(s['parts'])} parts, {sum(len(p['positions']) // 9 for p in s['parts'])} triangles")
for key in rig_keys:
    model["rig"][key] = source["rig"][key]
    print(f"rig {key}: {source['rig'][key]}")


def matrix(v):
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = v[0:3], v[3:6], v[6:9], v[9:12]
    return m


world = {}


def of(i):
    if i not in world:
        p = nodes[i]["parent"]
        world[i] = (of(p) @ matrix(nodes[i]["transform"])) if 0 <= p < len(nodes) and p != i else matrix(nodes[i]["transform"])
    return world[i]


rest = []
for j, nd in enumerate(nodes):
    wj = of(j)
    tn = wj[:3, :3] / np.linalg.norm(wj[:3, :3], axis=0)
    for p in nd["parts"]:
        moved = dict(p)
        q = np.array(p["positions"]).reshape(-1, 3)
        moved["positions"] = [round(float(v), 5) for v in (wj @ np.c_[q, np.ones(len(q))].T).T[:, :3].reshape(-1)]
        if p.get("normals"):
            n = np.array(p["normals"]).reshape(-1, 3) @ tn.T
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            moved["normals"] = [round(float(v), 4) for v in n.reshape(-1)]
        rest.append(moved)
model["parts"] = rest
model.setdefault("meshy", {})["taken"] = {"from": os.path.basename(source_path), "nodes": names}
json.dump(model, open(path, "w"), separators=(",", ":"))
print("written", path)
