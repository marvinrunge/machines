"""Grows rig nodes' parts in place, so pieces that stand apart in the original touch (the Geo Locator's leg segments,
user 2026-11-30). Each node's parts are scaled evenly in its own space about one point: its pivot (the joint it turns
on, so the piece reaches further from it), its tip (the lowest corner in the rest pose, so a foot stays on the ground
and grows up towards the leg) or its centre. Normals keep their direction under an even scale.
    python grow_parts.py <model.json> <out.json> <node regex>=<factor>[@pivot|@tip|@centre] [...]
e.g.  _thigh$=1.08@pivot _shin$=1.08@pivot _toe$=1.1@tip"""
import json, re, sys
import numpy as np

source, out, specs = sys.argv[1], sys.argv[2], sys.argv[3:]
model = json.load(open(source, encoding="utf-8"))
nodes = model["rig"]["nodes"]


def matrix(v):
    return np.array([[v[0], v[3], v[6], v[9]], [v[1], v[4], v[7], v[10]], [v[2], v[5], v[8], v[11]], [0, 0, 0, 1]])


world = {}


def of(i):
    if i not in world:
        p = nodes[i]["parent"]
        world[i] = (of(p) @ matrix(nodes[i]["transform"])) if 0 <= p < len(nodes) and p != i else matrix(nodes[i]["transform"])
    return world[i]


rules = []
for spec in specs:
    pattern, rest = spec.rsplit("=", 1)
    factor, _, about = rest.partition("@")
    rules.append((re.compile(pattern), float(factor), about or "pivot"))

for i, node in enumerate(nodes):
    rule = next((r for r in rules if r[0].search(node["name"])), None)
    parts = [p for p in node.get("parts", []) if p.get("positions")]
    if rule is None or not parts:
        continue
    _, factor, about = rule
    points = np.vstack([np.array(p["positions"]).reshape(-1, 3) for p in parts])
    if about == "pivot":
        centre = np.zeros(3)
    elif about == "centre":
        centre = (points.min(0) + points.max(0)) / 2
    elif about == "tip":
        rest = (of(i) @ np.c_[points, np.ones(len(points))].T).T[:, 2]
        centre = points[np.argmin(rest)]
    else:
        sys.exit(f"unknown point {about}")
    for p in parts:
        grown = centre + (np.array(p["positions"]).reshape(-1, 3) - centre) * factor
        p["positions"] = [round(float(v), 5) for v in grown.ravel()]
    print(f"{node['name']}: x{factor} about its {about}")

json.dump(model, open(out, "w", encoding="utf-8"), separators=(",", ":"))
print("written", out)
