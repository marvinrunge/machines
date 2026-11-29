"""An HD machine from the Overhauled mesh with Tripo's new paint, no fitting: export_overhauled.py wrote the Overhauled
nodes as a GLB with a fresh unwrap, Tripo textured it keeping the geometry but unwrapping each object anew (one texture set per object, normalised and
turned), so its meshes are laid back onto ours and snapped onto our corners, and its textures and UVs go onto the very
same triangles in the Overhauled export (classic/remake), each node its own set
in classic/meshy/textures/<name>-<node>/ (albedo.jpg, normal.jpg, orm.png: Tripo's metal-roughness map as it is, as
meshy_rig.py keeps Tripo's). Parts of other nodes can be taken from an HD export of another machine whose original
parts there are the same (Grunt 1's Tripo eye box and bolter on Grunt 2), and the emblem plate shows the cut-out
emblem (cut_emblem.py). Writes classic/built/models/red/<id>.json; rerun race_built.py after it.
    python compose_overhauled.py <classic> <id> <export.glb> <tripo.glb> <name> <emblem regex> <emblem texture>
                                 [<donor id> <node> ...]"""
import json, os, re, struct, sys
import numpy as np

classic, model_id, ours_path, tripo_path, name, emblem, emblem_texture = sys.argv[1:8]
donor_id, donor_nodes = (sys.argv[8], sys.argv[9:]) if len(sys.argv) > 8 else (None, [])


def glb(path):
    """Meshes of a GLB as {mesh name: (positions, normals, uvs, indices, material index)}, images, materials."""
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[12:16])[0]
    doc = json.loads(data[20:20 + n])
    binary = data[20 + n + 8:]
    sizes = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
    kinds = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}

    def accessor(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        kind = kinds[a["componentType"]]
        count = a["count"] * sizes[a["type"]]
        return np.frombuffer(binary, kind, count, start).reshape(a["count"], -1).copy()

    meshes = {}
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        for p in doc["meshes"][node["mesh"]]["primitives"]:
            at = p["attributes"]
            meshes[node.get("name", str(node["mesh"]))] = (
                accessor(at["POSITION"]), accessor(at["NORMAL"]), accessor(at["TEXCOORD_0"]),
                accessor(p["indices"]).reshape(-1), p.get("material"))

    def image(i):
        im = doc["images"][i]
        view = doc["bufferViews"][im["bufferView"]]
        start = view.get("byteOffset", 0)
        return binary[start:start + view["byteLength"]]

    return meshes, doc, image


ours, _, _ = glb(ours_path)
theirs, tdoc, timage = glb(tripo_path)


def register(ours, theirs):
    """Tripo's export is normalised and turned about the vertical (and may be mirrored): the similarity transform that
    lays all its meshes back onto ours, found over turns in 1-degree steps (as drawn and mirrored) and refined by
    Procrustes on nearest corners. Returns (scale * R, t) in glTF axes (y up) and the mean leftover distance."""
    A = np.concatenate([m[0] for m in ours.values()]).astype(float)
    B = np.concatenate([m[0] for m in theirs.values()]).astype(float)
    ca, cb = (A.min(0) + A.max(0)) / 2, (B.min(0) + B.max(0)) / 2
    scale = np.linalg.norm(A.max(0) - A.min(0)) / np.linalg.norm(B.max(0) - B.min(0))

    def near(X):
        d = ((X[:, None, :] - A[None, :, :]) ** 2).sum(2)
        k = d.argmin(1)
        return k, np.sqrt(d[np.arange(len(X)), k])

    best = None
    for mirror in (1, -1):
        for deg in range(0, 360, 1):
            r = np.radians(deg)
            R = np.array([[np.cos(r), 0, np.sin(r)], [0, 1, 0], [-np.sin(r), 0, np.cos(r)]]) @ np.diag([mirror, 1, 1])
            X = (B - cb) @ R.T * scale + ca
            err = near(X)[1].mean()
            if best is None or err < best[0]:
                best = (err, R * scale, ca - (R * scale) @ cb)
    M, t = best[1], best[2]
    for _ in range(20):
        X = B @ M.T + t
        k, _ = near(X)
        Y = A[k]
        mb, my = B.mean(0), Y.mean(0)
        H = (B - mb).T @ (Y - my)
        U, S, Vt = np.linalg.svd(H)
        D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
        R = Vt.T @ D @ U.T
        s = (S * np.diag(D)).sum() / ((B - mb) ** 2).sum()
        M, t = s * R, my - s * R @ mb
    return M, t, near(B @ M.T + t)[1]


M, t, left = register(ours, theirs)
print(f"Tripo laid back: mean {left.mean() * 1000:.2f} mm, worst {left.max() * 1000:.2f} mm (in our export's units)")
A_all = np.concatenate([m[0] for m in ours.values()]).astype(float)


# A machine already made this way (its hull done, now its track plates) is built on further; else the Overhauled export.
built = os.path.join(classic, "built", "models", "red", model_id + ".json")
source = json.load(open(built if os.path.exists(built) else os.path.join(classic, "remake", "models", "red", model_id + ".json")))
nodes = source["rig"]["nodes"]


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


# The original's winding: which way its triangles turn against their stored normals.
def winding(part):
    p = np.array(part["positions"]).reshape(-1, 3, 3)
    n = np.array(part["normals"]).reshape(-1, 3, 3).mean(1)
    return np.sign((np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * n).sum(1).mean())


for node_name, (opos, _, _, oidx, _) in ours.items():
    i = next(k for k, n in enumerate(nodes) if n["name"] == node_name)
    match = [k for k in theirs if k == node_name] or [k for k, m in theirs.items() if len(m[3]) == len(oidx)]
    assert len(match) == 1, f"{node_name}: no Tripo mesh of its own ({match})"
    tpos, tnrm, tuv, tidx, tmat = theirs[match[0]]
    # Tripo's corners laid back and snapped onto our corners (the same geometry), its normals turned alike.
    X = tpos.astype(float) @ M.T + t
    d = ((X[:, None, :] - opos[None, :, :].astype(float)) ** 2).sum(2)
    pos = opos[d.argmin(1)].astype(float)
    R = M / np.cbrt(abs(np.linalg.det(M)))
    nrm = tnrm.astype(float) @ R.T
    uv, idx = tuv, tidx
    material = tdoc["materials"][tmat]
    folder = os.path.join("meshy", "textures", f"{name}-{node_name}").replace("\\", "/")
    os.makedirs(os.path.join(classic, folder), exist_ok=True)
    maps = {}
    pbr = material.get("pbrMetallicRoughness", {})
    for map_key, ref in (("albedo", pbr.get("baseColorTexture")), ("orm", pbr.get("metallicRoughnessTexture")),
                         ("normal", material.get("normalTexture"))):
        if ref is None:
            continue
        data = timage(tdoc["textures"][ref["index"]]["source"])
        target = f"{folder}/{map_key}" + (".png" if data[:4] == b"\x89PNG" else ".jpg")
        open(os.path.join(classic, target), "wb").write(data)
        maps[map_key] = target
    # Our export's corners in the original's axes: glTF (x, y up, z) of the y-mirrored model is (x, z, y) here.
    corners = idx.reshape(-1, 3)
    P = pos[:, [0, 2, 1]].astype(float)
    N = nrm[:, [0, 2, 1]].astype(float)
    inv = np.linalg.inv(of(i))
    local = (inv @ np.c_[P, np.ones(len(P))].T).T[:, :3]
    turn = of(i)[:3, :3].T  # normals into the node: inverse transpose of the inverse
    nl = N @ turn.T
    nl /= np.linalg.norm(nl, axis=1, keepdims=True)
    old = [p for p in nodes[i]["parts"] if p.get("maps") or (p["texture"] and not re.search(emblem, p["texture"]))]
    want = winding(old[0])
    tri = local[corners]
    turned = np.sign((np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * nl[corners].mean(1)).sum(1))
    corners = np.where((turned != want)[:, None], corners[:, [0, 2, 1]], corners)
    flat = corners.reshape(-1)
    # Untinted: the game tints an original texture by its part's colour (the track plates' grey by red), and Tripo's
    # picture is painted already.
    part = {"diffuse": [1, 1, 1, old[0].get("diffuse", [1, 1, 1, 1])[3]], "ambient": [1, 1, 1],
            "emissive": old[0].get("emissive", [0, 0, 0])}
    part["texture"] = ""
    part["positions"] = [round(float(v), 5) for v in local[flat].reshape(-1)]
    part["normals"] = [round(float(v), 4) for v in nl[flat].reshape(-1)]
    part["uvs"] = [round(float(v), 6) for v in uv[flat].reshape(-1)]
    part["indices"] = list(range(len(flat)))
    part["maps"] = maps
    kept = [p for p in nodes[i]["parts"] if p not in old]
    for p in kept:
        if p["texture"] and re.search(emblem, p["texture"]):
            p["texture"] = emblem_texture
    nodes[i]["parts"] = kept + [part]
    print(f"{node_name}: {len(flat) // 3} triangles, Tripo mesh {match[0]}, maps {sorted(maps)}; kept {[p['texture'] for p in kept]}")

if donor_id:
    donor = json.load(open(os.path.join(classic, "built", "models", "red", donor_id + ".json")))
    for node_name in donor_nodes:
        d = next(n for n in donor["rig"]["nodes"] if n["name"] == node_name)
        n = next(n for n in nodes if n["name"] == node_name)
        n["parts"] = json.loads(json.dumps(d["parts"]))
        print(f"{node_name}: {len(d['parts'])} parts from {donor_id}")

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
source["parts"] = rest
source.setdefault("meshy", {}).setdefault("tripo textures", {})[name] = {
    "nodes": list(ours), "glb": os.path.basename(os.path.dirname(tripo_path)), "donor": donor_id, "from donor": donor_nodes}
out = os.path.join(classic, "built", "models", "red", model_id + ".json")
json.dump(source, open(out, "w"), separators=(",", ":"))
print("written", out)
