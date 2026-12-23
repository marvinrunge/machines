"""A piece's new mesh (piece_model.py: Meshy from the four views of its chosen redraw) laid onto the old rig, in place
of what the built export has in the piece's nodes. The step that ends the piece-by-piece route: the redraw kept each
view's outline, so the new mesh is laid by its bounding box onto the bounding box of the original's piece in its rest
pose (each axis scaled on its own: the joints stay where the old animation expects them), cut into the piece's rig
nodes (each triangle to the node whose original surface is nearest, smoothed) and stored in each node's own space.
Pieces that share the sheet (the other cannon, the other hover pod) get the same mesh, carried over by the turn or
mirror that takes the one original onto the other. A piece drawn turned (pieces.json's turn, a Reaper's leg at its
corner) is laid by its box in that turned frame; which way the turn runs in the rig's mirrored axes is tried too, and
the cut into its nodes splits a leg at the knee by itself. A GLB of several meshes named after the piece's nodes (loose
parts grouped by hand) is cut by those names instead. Tripo models (reduce_piece.py's) go in as Meshy's do.
    <blender's python> fit_piece.py <classic> <id> <piece> <model.glb> [--turn 0|90|180|270] [--name <texture folder>] [--even] [--wide <f>]
The mesh's front is not known from Meshy (it faces its models either way): all four turns about the vertical are
tried and the one whose surface lies nearest the original's is taken; a piece alike front and back needs --turn, and
the script says so when two turns fit about as well. Emblem plates of the original stay in their nodes, and so do
the eyes of an eye box (its glowing picture, which the game finds and lights), moved before the new screen where
the new mesh would hide them; an eye box's mesh comes from paint_piece.py and takes --turn 270. A built export
that does not exist yet starts as a copy of the Overhauled one. Maps go to classic/meshy/textures/<name>/ (albedo,
orm, normal), <name> by default <class>-<level>-<kind>-<piece> of the id. Writes the red export; rerun race_built.py
and tools/race-recolour.ps1 after it. Needs numpy: run with Blender's Python."""
import json, math, os, re, shutil, sys
import numpy as np

HERE = "C:/Projekte/machines/tools/tripo-hd"
sys.path.insert(0, HERE)
from compose_overhauled_glb import glb  # noqa: E402

EMBLEMS = re.compile(r"(logo\d(_b)?|gnt2l\d_b|bal4l\d_b|ksymb_b)\.bmp$")  # part_sheets.py's, kept as plates
args = sys.argv[1:]
# --even: one scale for all three axes (the middle one of the three), the piece centred on the original's box, so a mesh
# of other proportions keeps its own instead of being stretched (Builder 3 arm 2026-12-19: 28 % too thick).
EVEN = "--even" in args
if EVEN:
    args.remove("--even")
flags = {}
for flag in ("--turn", "--name", "--wide"):
    if flag in args:
        k = args.index(flag)
        flags[flag] = args[k + 1]
        del args[k:k + 2]
classic, model_id, piece_name, glb_path = args[:4]
name = flags.get("--name") or "-".join(model_id.lower().split("_")[:3] + [piece_name])
root = os.path.dirname(os.path.abspath(classic.rstrip("/\\")))
listing = json.load(open("C:/Projekte/machines/renders/hd-parts/grunt2-flammenwerfer/bau/pieces.json", encoding="utf-8"))["pieces"]
piece = next(p for p in listing if p["name"] == piece_name)
sharing = [p for p in listing if p.get("same") == piece_name]
TURN = math.radians(piece.get("turn") or 0.0)  # a piece drawn turned straight (a Reaper's leg at its corner)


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


def eyes(node, p):
    """The eye box's eyes: the picture on its front that glows (black, its white shapes lit by the emissive colour).
    The game finds and lights them (ActorView.Eyes), so they stay the original's on a new box."""
    return node["name"] == FACE and sum(p.get("emissive", [0])[:3]) > 0 and sum(p.get("diffuse", [1])[:3]) == 0


def shown(node):
    """A node's parts that the new mesh replaces: all but the emblem plates and the eye box's eyes."""
    return [p for p in node["parts"] if (p.get("texture") or p.get("maps"))
            and not EMBLEMS.search(p.get("texture", "")) and not eyes(node, p)]


def local_points(node):
    parts = shown(node)
    return np.concatenate([np.array(p["positions"], float).reshape(-1, 3) for p in parts]) if parts else np.zeros((0, 3))


def nearest(points, cloud, chunk=2000):
    """For each point the index of and the distance to the nearest point of the cloud."""
    index, far = np.zeros(len(points), int), np.zeros(len(points))
    for k in range(0, len(points), chunk):
        d = ((points[k:k + chunk, None, :] - cloud[None, :, :]) ** 2).sum(2)
        index[k:k + chunk], far[k:k + chunk] = d.argmin(1), np.sqrt(d.min(1))
    return index, far


# The original's piece in its rest pose (classic/remake, the Overhauled export): points with the node they belong to.
remake = json.load(open(os.path.join(classic, "remake", "models", "red", model_id + ".json")))
rnodes = remake["rig"]["nodes"]
FACE = rnodes[remake["rig"]["faceplate"]]["name"] if 0 <= remake["rig"].get("faceplate", -1) < len(rnodes) else None
EYE_LIFT = 0.004  # metres the eyes stand in front of the new box's screen: clear of it, too little to see
rof = world_of(rnodes)
cloud, owner = [], []
for i in piece["indices"]:
    tri = moved(rof(i), local_points(rnodes[i])).reshape(-1, 3, 3)
    if not len(tri):
        continue
    # corners, edge middles and middles: the surface, not only its corners (a large flat plate has few)
    samples = np.concatenate([tri.reshape(-1, 3), tri.mean(1), (tri[:, [0, 1, 2]] + tri[:, [1, 2, 0]]).reshape(-1, 3) / 2])
    cloud.append(samples); owner += [i] * len(samples)
cloud, owner = np.concatenate(cloud), np.array(owner)
lo, hi = cloud.min(0), cloud.max(0)

meshes, doc, image = glb(glb_path)
# A GLB of several meshes named after the piece's rig nodes (the loose parts already grouped into the segments, one
# material): those names say which node each triangle goes to, instead of the nearest-surface cut below.
NODE_OF = {rnodes[i]["name"]: i for i in piece["indices"]}
named = None
if len(meshes) > 1:
    assert all(k in NODE_OF for k in meshes), f"meshes {list(meshes)} are not all nodes of {piece_name} ({list(NODE_OF)})"
    assert len({m[4] for m in meshes.values()}) == 1, "the named meshes must share one material"
    parts, named, base = [], [], 0
    for k, (pos, nrm, uv, idx, mat) in meshes.items():
        parts.append((pos, nrm, uv, idx + base, mat)); named += [NODE_OF[k]] * (len(idx) // 3); base += len(pos)
    meshes = {"joined": tuple(np.concatenate([q[j] for q in parts]) for j in range(4)) + (parts[0][4],)}
    named = np.array(named)
    print("segments from the mesh names: " + ", ".join(f"{k} {len(v[3]) // 3}" for k, v in glb(glb_path)[0].items()))
assert len(meshes) == 1, f"one mesh expected, got {list(meshes)}"
gpos, gnrm, guv, gidx, gmat = next(iter(meshes.values()))
gpos, gnrm = gpos.astype(float), gnrm.astype(float)

# glTF (y up) into the original's left-handed axes (x forward, y sideways, z up), a mirror as in fit_weapon.py, after
# one of four turns about the vertical. Then the bounding box onto the original's, each axis on its own.
AXES = np.array([[0, 0, 1], [-1, 0, 0], [0, 1, 0]])


def about_z(a):
    return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])


# A piece drawn turned (sheet_glb.py's turn: its views along its own axes, not the machine's) is laid by its box in
# that turned frame and turned back afterwards. Which way the sheet's turn runs in the rig's mirrored axes is tried,
# as the four quarter turns are.
SIGNS = (1, -1) if TURN else (1,)


def laid(quarter, sign=1):
    a = math.radians(90 * quarter)
    turn = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    m = AXES @ turn
    back = about_z(sign * TURN)
    c = cloud @ back  # the original in the drawn frame (rows times back = back.T applied)
    clo, chi = c.min(0), c.max(0)
    p = gpos @ m.T
    scale = (chi - clo) / (p.max(0) - p.min(0))
    if EVEN:
        scale = np.full(3, np.median(scale))
    # --wide <f>: the width seen from the front (the original's y, sideways) times f, about the box's middle (Builder 3
    # arms 2026-12-19: "etwas schmaler in der Vorderansicht").
    if "--wide" in flags:
        scale = scale * np.array([1, float(flags["--wide"]), 1])
    if EVEN or "--wide" in flags:
        p = ((p - (p.min(0) + p.max(0)) / 2) * scale + (clo + chi) / 2) @ back.T
    else:
        p = ((p - p.min(0)) * scale + clo) @ back.T
    n = ((gnrm @ m.T) / scale) @ back.T
    return p, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9), scale


tries = []
for sign in SIGNS:
    for quarter in range(4):
        p, n, scale = laid(quarter, sign)
        there = nearest(p, cloud)[1].mean()
        back = nearest(cloud[::3], p)[1].mean()
        tries.append((there + back, quarter, scale, sign))
        print(f"turn {90 * quarter:3d}" + (f" drawn {'+' if sign > 0 else '-'}{piece['turn']}" if TURN else "")
              + f": surfaces {100 * (there + back) / 2:.1f} cm apart, scales " + " ".join(f"{s:.2f}" for s in scale))
best = sorted(tries, key=lambda t: t[0])
quarter = int(flags["--turn"]) // 90 if "--turn" in flags else best[0][1]
sign = best[0][3] if "--turn" not in flags else min((t for t in tries if t[1] == quarter), key=lambda t: t[0])[3]
if "--turn" not in flags and best[1][0] < best[0][0] * 1.15:
    print(f"turns {90 * best[0][1]} and {90 * best[1][1]} fit about as well: look at the result, name one with --turn")
P, N, scale = laid(quarter, sign)
uneven = scale.max() / scale.min()
print(f"taken: turn {90 * quarter}" + (f", drawn {sign * piece['turn']}" if TURN else "") + f", scales {' '.join(f'{s:.2f}' for s in scale)}"
      + (f" (uneven by {100 * (uneven - 1):.0f} %: the mesh's proportions are not the original's)" if uneven > 1.25 else ""))

# Cut: each triangle to the node whose original surface is nearest, then each takes the label most of its neighbours
# have, so no stray triangle moves with another node.
corners = gidx.reshape(-1, 3)
label = owner[nearest(P[corners].mean(1), cloud)[0]] if named is None else named
if len(piece["indices"]) > 1 and named is None:
    key = {}
    weld = np.array([key.setdefault(tuple(v), len(key)) for v in np.round(P, 4)])[corners]
    by_corner = {}
    for t, tri in enumerate(weld):
        for v in tri:
            by_corner.setdefault(v, []).append(t)
    for _ in range(4):
        new = label.copy()
        for t, tri in enumerate(weld):
            around = label[[u for v in tri for u in by_corner[v] if u != t]]
            if len(around):
                values, counts = np.unique(around, return_counts=True)
                if counts.max() * 2 > len(around):
                    new[t] = values[counts.argmax()]
        label = new

path = os.path.join(classic, "built", "models", "red", model_id + ".json")
if not os.path.exists(path):
    shutil.copyfile(os.path.join(classic, "remake", "models", "red", model_id + ".json"), path)
    print("built export started from the Overhauled one")
model = json.load(open(path))
nodes = model["rig"]["nodes"]
of = world_of(nodes)

folder = f"meshy/textures/{name}"
os.makedirs(os.path.join(classic, folder), exist_ok=True)
material = doc["materials"][gmat]
pbr = material.get("pbrMetallicRoughness", {})
maps = {}
for kind, ref in (("albedo", pbr.get("baseColorTexture")), ("orm", pbr.get("metallicRoughnessTexture")),
                  ("normal", material.get("normalTexture"))):
    if ref is None:
        continue
    data = image(doc["textures"][ref["index"]]["source"])
    target = f"{folder}/{kind}" + (".png" if data[:4] == b"\x89PNG" else ".jpg")
    open(os.path.join(classic, target), "wb").write(data)
    maps[kind] = target


def winding(node):
    """+1 or -1: how the original's triangles in this node turn against their normals."""
    for p in node["parts"]:
        if p.get("normals"):
            tri = np.array(p["positions"], float).reshape(-1, 3, 3)
            n = np.array(p["normals"], float).reshape(-1, 3, 3).mean(1)
            return np.sign((np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * n).sum(1).mean()) or 1.0
    return 1.0


def part(local, normals, tris, want):
    tri = local[tris]
    turned = np.sign((np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * normals[tris].mean(1)).sum(1))
    flat = np.where((turned != want)[:, None], tris[:, [0, 2, 1]], tris).reshape(-1)
    return {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "",
            "positions": [round(float(v), 5) for v in local[flat].reshape(-1)],
            "normals": [round(float(v), 4) for v in normals[flat].reshape(-1)],
            "uvs": [round(float(v), 6) for v in guv[flat].reshape(-1)],
            "indices": list(range(len(flat))), "maps": maps}


def lifted(i, p):
    """An eye part moved along its normal until it stands EYE_LIFT before what the new mesh has behind and round it."""
    world = moved(of(i), np.array(p["positions"], float).reshape(-1, 3))
    turn = of(i)[:3, :3] / np.linalg.norm(of(i)[:3, :3], axis=0)
    n = (np.array(p["normals"], float).reshape(-1, 3) @ turn.T).mean(0)
    n /= np.linalg.norm(n)
    mid, reach = world.mean(0), np.abs(world - world.mean(0)).max() * 1.1
    side = P - mid
    near = np.linalg.norm(side - np.outer(side @ n, n), axis=1) < reach  # the mesh's corners behind or beside the eyes
    if not near.any():
        return p
    push = (P[near] @ n).max() + EYE_LIFT - (world @ n).min()
    if push <= 0:
        return p
    out = dict(p)
    out["positions"] = [round(float(v), 5) for v in moved(np.linalg.inv(of(i)), world + push * n).reshape(-1)]
    print(f"  eyes moved {100 * push:.1f} cm forward onto the new screen")
    return out


def put(i, local, normals, tris):
    kept = [lifted(i, p) if eyes(nodes[i], p) and i in piece["indices"] else p
            for p in nodes[i]["parts"] if p not in shown(nodes[i])]
    nodes[i]["parts"] = kept + ([part(local, normals, tris, winding(rnodes[i]))] if len(tris) else [])
    print(f"  {nodes[i]['name']} (#{i}): {len(tris)} triangles" + (f", {len(kept)} part(s) kept" if kept else ""))


def carried(a, b):
    """The turn or mirror (4x4, in the nodes' own spaces) that takes original node a's points onto node b's: the same
    mesh used twice, as it is or mirrored. None where the two are not the same mesh."""
    A, B = local_points(rnodes[a]), local_points(rnodes[b])
    if len(A) != len(B) or not len(A):
        return None
    ca, cb = A.mean(0), B.mean(0)
    u, _, vt = np.linalg.svd((A - ca).T @ (B - cb))
    r = (u @ vt).T
    if np.abs((A - ca) @ r.T + cb - B).max() > 0.01:  # not corner for corner: the same corners in another order
        return None
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = r, cb - r @ ca
    return m


print(f"{piece_name}:")
done = {}
for i in piece["indices"]:
    tris = corners[label == i]
    inv = np.linalg.inv(of(i))
    turn = of(i)[:3, :3] / np.linalg.norm(of(i)[:3, :3], axis=0)
    local, normals = moved(inv, P), N @ turn
    put(i, local, normals, tris)
    done[i] = (local, normals, tris)
own = nearest(cloud[::3], P)[1].mean()
for other in sharing:
    pairs = list(zip(piece["indices"], other["indices"]))
    carry = {j: carried(i, j) for i, j in pairs}
    if all(m is not None for m in carry.values()):
        print(f"{other['name']} (the same mesh):")
        for i, j in pairs:
            local, normals, tris = done[i]
            put(j, moved(carry[j], local), normals @ carry[j][:3, :3].T, tris)
        continue
    # Not the same corners in the same order (a mirrored twin built anew): the piece mirrored across the machine's
    # middle, if that lies on the twin's original as well as the piece lies on its own.
    mirror = np.array([1.0, -1.0, 1.0])
    twin = np.concatenate([moved(rof(j), local_points(rnodes[j])) for j in other["indices"]])
    far = nearest(twin[::3], P * mirror)[1].mean()
    if far > 1.5 * own + 0.02:
        print(f"{other['name']}: neither the same mesh nor its mirror image ({100 * far:.1f} cm off), left as it is")
        continue
    print(f"{other['name']} (the mirror image, {100 * far:.1f} cm off its original; the piece itself {100 * own:.1f} cm):")
    for i, j in pairs:
        turn = of(j)[:3, :3] / np.linalg.norm(of(j)[:3, :3], axis=0)
        put(j, moved(np.linalg.inv(of(j)), P * mirror), (N * mirror) @ turn, corners[label == i])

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
model.setdefault("meshy", {}).setdefault("pieces", {})[piece_name] = {
    "glb": os.path.relpath(glb_path, root).replace("\\", "/"), "textures": folder, "turn": 90 * quarter, "drawn turn": sign * (piece.get("turn") or 0.0),
    "scales": [round(float(s), 3) for s in scale], "shared with": [p["name"] for p in sharing]}
json.dump(model, open(path, "w"), separators=(",", ":"))
print("written", path)
