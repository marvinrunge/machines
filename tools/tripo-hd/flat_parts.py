"""The flat list of a built export ("parts", the whole machine standing, for whatever draws it without its rig) made
anew from its rig's nodes, after hex_pelvis.py, mirror_thin.py or gatling_built.py changed those.
    python flat_parts.py <built.json> [<out.json>]      (any Python 3)"""
import json, math, sys

data = json.load(open(sys.argv[1], encoding="utf-8"))
nodes = data["rig"]["nodes"]


def world(i):
    """Columns x, y, z and the place, as in "transform"."""
    t = nodes[i]["transform"]
    p = nodes[i]["parent"]
    if not 0 <= p < len(nodes) or p == i:
        return t
    w = world(p)
    turn = lambda v: [w[k] * v[0] + w[3 + k] * v[1] + w[6 + k] * v[2] for k in range(3)]
    return turn(t[0:3]) + turn(t[3:6]) + turn(t[6:9]) + [a + b for a, b in zip(turn(t[9:12]), w[9:12])]


flat = []
for i, node in enumerate(nodes):
    w = world(i)
    scale = [math.hypot(*w[3 * a:3 * a + 3]) for a in range(3)]
    for part in node.get("parts") or []:
        P, N = part["positions"], part.get("normals") or []
        new = dict(part)
        new["positions"] = [round(sum(w[3 * a + k] * P[v + a] for a in range(3)) + w[9 + k], 5) for v in range(0, len(P), 3) for k in range(3)]
        if N:
            new["normals"] = [round(sum(w[3 * a + k] / scale[a] * N[v + a] for a in range(3)), 4) for v in range(0, len(N), 3) for k in range(3)]
        flat.append(new)
box = lambda parts: [round(f(x for p in parts for x in p["positions"][k::3]), 3) for f in (min, max) for k in range(3)]
print("was", len(data["parts"]), "parts, box", box(data["parts"]), "-> now", len(flat), "parts, box", box(flat))
data["parts"] = flat
json.dump(data, open(sys.argv[-1], "w", encoding="utf-8"), separators=(",", ":"))
