"""The hand-built, Tripo-painted auto cannon of the Reaper 3 into its rig. It was built in piece.glb's frame on the old
cannon's own measures, so it is laid in place rigidly (no box fit): the frame is found by laying piece.glb itself onto
the old gun's surface. The game turns each gun node about its x axis as it fires (RigView.Fire), the old cannon whole;
here only the barrels and their holder ("spin") go into the gun node, housing, plate, drum and hinges ("fix") into
l_gun / r_gun above it, which do not turn. The right cannon gets the same, carried over as the old one was.
    <blender's python> fit_gun.py <classic> <painted.glb> [--name <texture folder prefix>]"""
import json, math, os, shutil, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "..", "tools", "tripo-hd"))
from compose_overhauled_glb import glb  # noqa: E402

args = sys.argv[1:]
name = "aggressor-3-assassin-l_gun-hand"
if "--name" in args:
    k = args.index("--name")
    name = args[k + 1]
    del args[k:k + 2]
classic, painted = args[:2]
MODEL = "AGGRESSOR_3_ASSASSIN_LR_AUTO_CANNON_X2"
GUN = {"left": (13, 16), "right": (14, 15)}  # (holder node, turning gun node)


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


def moved(m, points):
    return (m @ np.c_[points, np.ones(len(points))].T).T[:, :3]


def nearest(points, cloud, chunk=2000):
    far = np.zeros(len(points))
    for k in range(0, len(points), chunk):
        far[k:k + chunk] = np.sqrt(((points[k:k + chunk, None, :] - cloud[None, :, :]) ** 2).sum(2).min(1))
    return far


def pts(node):
    return np.concatenate([np.array(p["positions"], float).reshape(-1, 3) for p in node["parts"]])


remake = json.load(open(os.path.join(classic, "remake", "models", "red", MODEL + ".json")))
rnodes = remake["rig"]["nodes"]
rof = world_of(rnodes)
old = moved(rof(16), pts(rnodes[16]))
lo, hi = old.min(0), old.max(0)

# piece.glb's frame (glTF, y up) into the rig's: one of the four turns of fit_piece.py, at scale 1.
AXES = np.array([[0, 0, 1], [-1, 0, 0], [0, 1, 0]])
piece = next(iter(glb(os.path.join(HERE, "..", "piece.glb"))[0].values()))[0].astype(float)
best = None
for quarter in range(4):
    a = math.radians(90 * quarter)
    turn = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    m = AXES @ turn
    p = piece @ m.T
    t = lo - p.min(0)
    off = nearest(p + t, old).mean()
    if best is None or off < best[0]:
        best = (off, quarter, m, t, (p.max(0) - p.min(0)) / (hi - lo))
off, quarter, M, T, scale = best
print(f"frame: turn {90 * quarter}, piece.glb {100 * off:.2f} cm off the old gun, scales {np.round(scale, 3)}")
assert off < 0.01 and np.allclose(scale, 1, atol=0.01), "piece.glb does not lie on the old gun"

meshes, doc, image = glb(painted)
print("meshes", list(meshes))
path = os.path.join(classic, "built", "models", "red", MODEL + ".json")
if not os.path.exists(path):
    shutil.copyfile(os.path.join(classic, "remake", "models", "red", MODEL + ".json"), path)
    print("built export started from the Overhauled one")
model = json.load(open(path))
nodes = model["rig"]["nodes"]
of = world_of(nodes)


def maps_of(mesh, kind_name):
    material = doc["materials"][mesh[4]]
    pbr = material.get("pbrMetallicRoughness", {})
    folder = f"meshy/textures/{name}-{kind_name}"
    os.makedirs(os.path.join(classic, folder), exist_ok=True)
    out = {}
    for kind, ref in (("albedo", pbr.get("baseColorTexture")), ("orm", pbr.get("metallicRoughnessTexture")),
                      ("normal", material.get("normalTexture"))):
        if ref is None:
            continue
        data = image(doc["textures"][ref["index"]]["source"])
        target = f"{folder}/{kind}" + (".png" if data[:4] == b"\x89PNG" else ".jpg")
        open(os.path.join(classic, target), "wb").write(data)
        out[kind] = target
    return out


def winding(node):
    for p in node["parts"]:
        if p.get("normals"):
            tri = np.array(p["positions"], float).reshape(-1, 3, 3)
            n = np.array(p["normals"], float).reshape(-1, 3, 3).mean(1)
            return np.sign((np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * n).sum(1).mean()) or 1.0
    return 1.0


WANT = winding(rnodes[16])


def part(local, normals, uv, tris, maps):
    tri = local[tris]
    turned = np.sign((np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * normals[tris].mean(1)).sum(1))
    flat = np.where((turned != WANT)[:, None], tris[:, [0, 2, 1]], tris).reshape(-1)
    return {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "",
            "positions": [round(float(v), 5) for v in local[flat].reshape(-1)],
            "normals": [round(float(v), 4) for v in normals[flat].reshape(-1)],
            "uvs": [round(float(v), 6) for v in uv[flat].reshape(-1)],
            "indices": list(range(len(flat))), "maps": maps}


# The right gun is the left one carried over: the turn or mirror taking the old left gun's points onto the right's.
A, B = pts(rnodes[16]), pts(rnodes[15])
ca, cb = A.mean(0), B.mean(0)
u, _, vt = np.linalg.svd((A - ca).T @ (B - cb))
R = (u @ vt).T
assert np.abs((A - ca) @ R.T + cb - B).max() < 0.01, "the right gun is not the left one's corners"
carry = np.eye(4)
carry[:3, :3], carry[:3, 3] = R, cb - R @ ca
to_right = rof(15) @ carry @ np.linalg.inv(rof(16))  # world of the left gun's points to the right's
print("right gun: det", round(float(np.linalg.det(R)), 3))

for kind_name, mesh in meshes.items():
    target = {"spin": 1, "fix": 0}[kind_name]
    gpos, gnrm, guv, gidx, _ = mesh
    W = gpos.astype(float) @ M.T + T
    NW = gnrm.astype(float) @ M.T
    tris = gidx.reshape(-1, 3)
    maps = maps_of(mesh, kind_name)
    for side, nodes_of in GUN.items():
        i = nodes_of[target]
        w, nw = (W, NW) if side == "left" else (moved(to_right, W), NW @ to_right[:3, :3].T)
        nw = nw / np.maximum(np.linalg.norm(nw, axis=1, keepdims=True), 1e-9)
        rot = of(i)[:3, :3] / np.linalg.norm(of(i)[:3, :3], axis=0)
        local = moved(np.linalg.inv(of(i)), w)
        kept = [p for p in nodes[i]["parts"] if not p.get("texture", "").startswith("models/texture4/brrl")]
        nodes[i]["parts"] = kept + [part(local, nw @ rot, guv, tris, maps)]
        c = (local.min(0) + local.max(0)) / 2
        print(f"  {kind_name} -> {nodes[i]['name']} (#{i}): {len(tris)} triangles, centre y {c[1]:+.4f} z {c[2]:+.4f}"
              + (f", {len(kept)} kept" if kept else ""))

rest = []
for j, nd in enumerate(nodes):
    wj = of(j)
    tn = wj[:3, :3] / np.linalg.norm(wj[:3, :3], axis=0)
    for p in nd["parts"]:
        flat = dict(p)
        flat["positions"] = [round(float(v), 5) for v in moved(wj, np.array(p["positions"], float).reshape(-1, 3)).reshape(-1)]
        if p.get("normals"):
            n = np.array(p["normals"], float).reshape(-1, 3) @ tn.T
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            flat["normals"] = [round(float(v), 4) for v in n.reshape(-1)]
        rest.append(flat)
model["parts"] = rest
model.setdefault("meshy", {}).setdefault("pieces", {})["l_gun"] = {
    "glb": os.path.relpath(painted, os.path.dirname(os.path.abspath(classic.rstrip("/\\")))).replace("\\", "/"),
    "textures": f"meshy/textures/{name}-fix, -spin", "hand": True, "shared with": ["r_gun"]}
json.dump(model, open(path, "w"), separators=(",", ":"))
print("written", path)
