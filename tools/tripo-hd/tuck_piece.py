"""Pushes back in what a piece's new mesh has standing out beyond a wall: a mend after fit_piece.py, where Meshy
built a ledge the original does not have (the Commander 5's hull: below its back wall a shelf half a metre deep
and three wide, where the original's hip has only a narrow point; user 2026-12-07: "hinten steht da ein bisschen
was über am unteren Rücken").
    <blender's python> tuck_piece.py <classic> <id> <piece> --axis x --beyond -0.92 [--low 2.5] [--high 3.8] [--keep 0.15]
Works in the machine's rest pose, in its own axes (x forward, y sideways, z up, metres). Every corner of the piece's
new mesh that lies beyond the wall (--beyond: below that value on --axis; with --far above it) and between the
heights --low and --high is moved towards the wall, keeping --keep of its distance from it (0 lays it flat on the
wall; a little keeps a lip and the faces apart). The surface stays in one piece, since a corner on the wall does
not move. Emblem plates and an eye box's eyes are left alone. The tuck is noted in the export's "meshy" entry of
the piece, and one noted there is not done twice; fit_piece.py starts the entry afresh."""
import argparse, json, os
import numpy as np

a = argparse.ArgumentParser()
a.add_argument("classic"); a.add_argument("id"); a.add_argument("piece")
a.add_argument("--axis", choices="xyz", default="x")
a.add_argument("--beyond", type=float, required=True)
a.add_argument("--far", action="store_true")
a.add_argument("--low", type=float, default=-1e9)
a.add_argument("--high", type=float, default=1e9)
a.add_argument("--keep", type=float, default=0.15)
o = a.parse_args()
root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
piece = next(p for p in json.load(open(os.path.join(root, "renders", "hd-parts", o.id, "pieces.json"), encoding="utf-8"))["pieces"]
             if p["name"] == o.piece)
path = os.path.join(o.classic, "built", "models", "red", o.id + ".json")
model = json.load(open(path))
nodes = model["rig"]["nodes"]
note = {"axis": o.axis, "beyond": o.beyond, "far": o.far, "low": o.low, "high": o.high, "keep": o.keep}
entry = model.get("meshy", {}).get("pieces", {}).get(o.piece)
if entry is None:
    raise SystemExit(f"{o.piece} has no new mesh in {path}: run fit_piece.py first")
if note in entry.get("tucked", []):
    raise SystemExit("this tuck is already in the export")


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


k, sign, moved, deepest = "xyz".index(o.axis), (1 if o.far else -1), 0, 0.0
for i in piece["indices"]:
    turn = of(i)[:3, :3] / np.linalg.norm(of(i)[:3, :3], axis=0)
    for part in nodes[i]["parts"]:
        if not part.get("maps"):  # an emblem plate or the eyes: the original's, left where it is
            continue
        local = np.array(part["positions"], float).reshape(-1, 3)
        p = (of(i) @ np.c_[local, np.ones(len(local))].T).T[:, :3]
        out = sign * (p[:, k] - o.beyond)  # how far beyond the wall
        hit = (out > 0) & (p[:, 2] >= o.low) & (p[:, 2] <= o.high)
        if not hit.any():
            continue
        deepest = max(deepest, float(out[hit].max()))
        p[hit, k] = o.beyond + sign * out[hit] * o.keep
        back = (np.linalg.inv(of(i)) @ np.c_[p, np.ones(len(p))].T).T[:, :3]
        part["positions"] = [round(float(v), 5) for v in back.reshape(-1)]
        if part.get("normals"):  # squeezed along one axis, a face's normal turns towards it
            n = np.array(part["normals"], float).reshape(-1, 3) @ turn.T
            n[hit, k] /= max(o.keep, 0.05)
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            part["normals"] = [round(float(v), 4) for v in (n @ turn).reshape(-1)]
        moved += int(hit.sum())
        print(f"  {nodes[i]['name']}: {int(hit.sum())} corners moved")
if not moved:
    raise SystemExit("nothing lies beyond that wall")
rest = []  # the export's list of all parts in the rest pose, as fit_piece.py writes it
for j, node in enumerate(nodes):
    turn = of(j)[:3, :3] / np.linalg.norm(of(j)[:3, :3], axis=0)
    for part in node["parts"]:
        flat = dict(part)
        local = np.array(part["positions"], float).reshape(-1, 3)
        flat["positions"] = [round(float(v), 5) for v in (of(j) @ np.c_[local, np.ones(len(local))].T).T[:, :3].reshape(-1)]
        if part.get("normals"):
            n = np.array(part["normals"], float).reshape(-1, 3) @ turn.T
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            flat["normals"] = [round(float(v), 4) for v in n.reshape(-1)]
        rest.append(flat)
model["parts"] = rest
entry.setdefault("tucked", []).append(note)
json.dump(model, open(path, "w"), separators=(",", ":"))
print(f"{moved} corners tucked in, the farthest stood {100 * deepest:.0f} cm out and now stands {100 * deepest * o.keep:.0f} cm out; written {path}")
