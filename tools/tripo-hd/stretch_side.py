"""Stretches one node's fitted parts on one side of the machine in an export JSON, after meshy_rig.py: the world
coordinate <axis> (0 x forward, 1 y left in the original's axes as the JSON stores them, 2 up) beyond <from> is scaled
away from <from> so its far end lands at <to>; the rest stays. The model's rest-pose parts are rebuilt from the nodes.
    python stretch_side.py <model.json> <node> <axis> <from> <to>"""
import json, sys
import numpy as np

path, name, axis, start, end = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
model = json.load(open(path))
nodes = model["rig"]["nodes"]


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


i = next(k for k, n in enumerate(nodes) if n["name"] == name)
w, inv = of(i), np.linalg.inv(of(i))
for part in nodes[i]["parts"]:
    if not part.get("maps"):
        continue
    q = np.array(part["positions"]).reshape(-1, 3)
    p = (w @ np.c_[q, np.ones(len(q))].T).T[:, :3]
    far = p[:, axis].min() if end < start else p[:, axis].max()
    k = (end - start) / (far - start)
    side = (p[:, axis] - start) * (end - start) > 0
    scale = np.where(side, k, 1.0)
    p[:, axis] = np.where(side, start + (p[:, axis] - start) * k, p[:, axis])
    part["positions"] = [round(c, 5) for c in (inv @ np.c_[p, np.ones(len(p))].T).T[:, :3].reshape(-1)]
    nr = np.array(part["normals"]).reshape(-1, 3)
    turn = w[:3, :3]
    n = nr @ turn.T
    n[:, axis] /= scale
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    part["normals"] = [round(c, 4) for c in (n @ np.linalg.inv(turn).T).reshape(-1)]
    print(f"{name}: far end {far:.3f} -> {end:.3f} (x{k:.3f} beyond {start})")
# The rest-pose parts: every node's parts in world space, as meshy_rig.py writes them.
rest = []
for j, node in enumerate(nodes):
    wj = of(j)
    t = wj[:3, :3] / np.linalg.norm(wj[:3, :3], axis=0)
    for part in node["parts"]:
        moved = dict(part)
        q = np.array(part["positions"]).reshape(-1, 3)
        moved["positions"] = [round(c, 5) for c in (wj @ np.c_[q, np.ones(len(q))].T).T[:, :3].reshape(-1)]
        if part.get("normals"):
            n = np.array(part["normals"]).reshape(-1, 3) @ t.T
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            moved["normals"] = [round(c, 4) for c in n.reshape(-1)]
        rest.append(moved)
model["parts"] = rest
json.dump(model, open(path, "w"), separators=(",", ":"))
