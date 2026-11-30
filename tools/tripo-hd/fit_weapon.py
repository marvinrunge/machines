"""A new weapon made by Tripo from a Gemini sheet (not a retexture: its own shape) put on a machine's weapon mount in
place of what the built export has there. The original's parts of the mount node (classic/remake, the Overhauled
export) give the place: the new weapon's rear end goes to the original's rear end, its muzzle points the original's
way (+x), its inner flank (towards the hull) lies on the original's inner flank, its middle at the original's height;
its length is the original's times <length factor> (the new one is stockier; 1 makes it as long).
Tripo's GLB: glTF axes, y up, the muzzle along <tip> (+z: as look_glb.py's first view shows it, from the front).
The original's axes are left-handed (the game reads them x, z, y): glTF (x, y, z) of a right-handed model is (z, -x, y)
here with the muzzle along +z, a mirror, so the model is not seen mirrored in the game.
Maps go to classic/meshy/textures/<name>/ (albedo, orm as Tripo's metal-roughness, normal). Writes the built red
export; rerun race_built.py after it.
    python fit_weapon.py <classic> <id> <node> <tripo.glb> <name> [length factor] [tip +z|-z|+x|-x]"""
import json, os, sys
import numpy as np

sys.argv += [None] * 2
classic, model_id, node_name, tripo_path, name = sys.argv[1:6]
factor = float(sys.argv[6] or 1.0)
tip = sys.argv[7] or "+z"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compose_overhauled_glb import glb  # noqa: E402

meshes, doc, image = glb(tripo_path)
assert len(meshes) == 1, f"one mesh expected, got {list(meshes)}"
gpos, gnrm, guv, gidx, gmat = next(iter(meshes.values()))
gpos, gnrm = gpos.astype(float), gnrm.astype(float)

# glTF -> ours with the muzzle along glTF +z first, then (z, -x, y).
turn_tip = {"+z": np.eye(3), "-z": np.diag([-1, 1, -1]),
            "+x": np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]]), "-x": np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]])}[tip]
axes = np.array([[0, 0, 1], [-1, 0, 0], [0, 1, 0]]) @ turn_tip
P = gpos @ axes.T
N = gnrm @ axes.T


def matrix(v):
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = v[0:3], v[3:6], v[6:9], v[9:12]
    return m


def world_of(nodes):
    world = {}

    def of(i):
        if i not in world:
            p = nodes[i]["parent"]
            world[i] = (of(p) @ matrix(nodes[i]["transform"])) if 0 <= p < len(nodes) and p != i else matrix(nodes[i]["transform"])
        return world[i]
    return of


# The original's mount node in the Overhauled export: where the new weapon goes.
remake = json.load(open(os.path.join(classic, "remake", "models", "red", model_id + ".json")))
rnodes = remake["rig"]["nodes"]
rof = world_of(rnodes)
ri = next(k for k, n in enumerate(rnodes) if n["name"] == node_name)
shown = [p for p in rnodes[ri]["parts"] if p.get("texture") or p.get("maps")]
O = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in shown])
O = (rof(ri) @ np.c_[O, np.ones(len(O))].T).T[:, :3]
lo, hi = O.min(0), O.max(0)
inner_side = 1 if abs(hi[1]) < abs(lo[1]) else -1  # the flank nearer the machine's middle (y = 0)

scale = (hi[0] - lo[0]) * factor / (P[:, 0].max() - P[:, 0].min())
P *= scale
move = np.array([lo[0] - P[:, 0].min(),
                 (hi[1] - P[:, 1].max()) if inner_side > 0 else (lo[1] - P[:, 1].min()),
                 (lo[2] + hi[2]) / 2 - (P[:, 2].min() + P[:, 2].max()) / 2])
P += move
print(f"original {node_name}: x {lo[0]:.2f}..{hi[0]:.2f} y {lo[1]:.2f}..{hi[1]:.2f} z {lo[2]:.2f}..{hi[2]:.2f}")
print(f"new: scale {scale:.3f}, x {P[:, 0].min():.2f}..{P[:, 0].max():.2f} y {P[:, 1].min():.2f}..{P[:, 1].max():.2f} "
      f"z {P[:, 2].min():.2f}..{P[:, 2].max():.2f}")

# Into the built export's mount node.
path = os.path.join(classic, "built", "models", "red", model_id + ".json")
model = json.load(open(path))
nodes = model["rig"]["nodes"]
of = world_of(nodes)
i = next(k for k, n in enumerate(nodes) if n["name"] == node_name)
inv = np.linalg.inv(of(i))
local = (inv @ np.c_[P, np.ones(len(P))].T).T[:, :3]
nl = N @ of(i)[:3, :3]  # into the node: the transpose of its turn (no scale)
nl /= np.maximum(np.linalg.norm(nl, axis=1, keepdims=True), 1e-9)

# Winding as the original's parts turn against their normals.
op = np.array(shown[0]["positions"]).reshape(-1, 3, 3)
on = np.array(shown[0]["normals"]).reshape(-1, 3, 3).mean(1)
want = np.sign((np.cross(op[:, 1] - op[:, 0], op[:, 2] - op[:, 0]) * on).sum(1).mean())
corners = gidx.reshape(-1, 3)
tri = local[corners]
turned = np.sign((np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * nl[corners].mean(1)).sum(1))
corners = np.where((turned != want)[:, None], corners[:, [0, 2, 1]], corners)
flat = corners.reshape(-1)

folder = f"meshy/textures/{name}"
os.makedirs(os.path.join(classic, folder), exist_ok=True)
material = doc["materials"][gmat]
pbr = material.get("pbrMetallicRoughness", {})
maps = {}
for key, ref in (("albedo", pbr.get("baseColorTexture")), ("orm", pbr.get("metallicRoughnessTexture")),
                 ("normal", material.get("normalTexture"))):
    if ref is None:
        continue
    data = image(doc["textures"][ref["index"]]["source"])
    target = f"{folder}/{key}" + (".png" if data[:4] == b"\x89PNG" else ".jpg")
    open(os.path.join(classic, target), "wb").write(data)
    maps[key] = target
part = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "",
        "positions": [round(float(v), 5) for v in local[flat].reshape(-1)],
        "normals": [round(float(v), 4) for v in nl[flat].reshape(-1)],
        "uvs": [round(float(v), 6) for v in guv[flat].reshape(-1)],
        "indices": list(range(len(flat))), "maps": maps}
nodes[i]["parts"] = [part]
print(f"{node_name}: {len(flat) // 3} triangles, maps {sorted(maps)}")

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
model.setdefault("meshy", {}).setdefault("tripo weapons", {})[node_name] = {
    "glb": os.path.basename(os.path.dirname(tripo_path)), "textures": folder, "length factor": factor}
json.dump(model, open(path, "w"), separators=(",", ":"))
print("written", path)
