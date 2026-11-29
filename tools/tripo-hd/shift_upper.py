"""Shifts the upper half of one node's fitted parts sideways in an export JSON, after meshy_rig.py and stretch_side.py:
every corner moves along world <axis> by <shift> times a ramp of its height, 0 at or below <low>, the full shift at or
above <high>, smooth in between, so a lower box already flush with the wheels stays where it is while the upper body
(and what sits on it) is centred over the eye box. Normals follow the shear. The model's rest-pose parts are rebuilt.
    python shift_upper.py <model.json> <node> <axis> <shift> <low> <high>"""
import json, sys
import numpy as np

path, name, axis, shift, low, high = sys.argv[1], sys.argv[2], int(sys.argv[3]), *map(float, sys.argv[4:7])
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
turn = w[:3, :3]
for part in nodes[i]["parts"]:
    if not part.get("maps"):
        continue
    q = np.array(part["positions"]).reshape(-1, 3)
    p = (w @ np.c_[q, np.ones(len(q))].T).T[:, :3]
    t = np.clip((p[:, 2] - low) / (high - low), 0, 1)
    ramp = t * t * (3 - 2 * t)
    slope = shift * 6 * t * (1 - t) / (high - low)  # d(offset)/d(height)
    p[:, axis] += shift * ramp
    part["positions"] = [round(c, 5) for c in (inv @ np.c_[p, np.ones(len(p))].T).T[:, :3].reshape(-1)]
    n = np.array(part["normals"]).reshape(-1, 3) @ turn.T
    n[:, 2] -= slope * n[:, axis]  # inverse transpose of the shear
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    part["normals"] = [round(c, 4) for c in (n @ np.linalg.inv(turn).T).reshape(-1)]
    print(f"{name}: {len(p)} corners, {int((ramp > 0.999).sum())} moved the full {shift}, {int((ramp < 0.001).sum())} stayed")
rest = []
for j, node in enumerate(nodes):
    wj = of(j)
    tn = wj[:3, :3] / np.linalg.norm(wj[:3, :3], axis=0)
    for part in node["parts"]:
        moved = dict(part)
        q = np.array(part["positions"]).reshape(-1, 3)
        moved["positions"] = [round(c, 5) for c in (wj @ np.c_[q, np.ones(len(q))].T).T[:, :3].reshape(-1)]
        if part.get("normals"):
            n = np.array(part["normals"]).reshape(-1, 3) @ tn.T
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            moved["normals"] = [round(c, 4) for c in n.reshape(-1)]
        rest.append(moved)
model["parts"] = rest
json.dump(model, open(path, "w"), separators=(",", ":"))
