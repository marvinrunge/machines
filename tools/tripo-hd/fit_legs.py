"""One new leg (a Meshy or Tripo model of a single leg) put on every leg of a walker: fitted onto one reference leg of
the built export, cut into its segments, and each segment laid onto the matching segment of every leg, so all legs
share one mesh, one UV layout and one texture (the Geo Locator, user 2026-11-30).

    python fit_legs.py <classic> <id> <leg.glb> <name> [reference leg prefix, default r1] [turn degrees]

- Axes: the GLB is right-handed with y up; ours are the original's left-handed (x forward, y left, z up), so glTF
  (x, y, z) becomes (z, -x, y), a mirror, as in fit_weapon.py, and the model is not seen mirrored in the game.
- Fit: the leg is laid onto the reference leg's segments (classic/built, rest pose) by turning it about the vertical
  (every 10 degrees, or the given turn alone), scaling and moving it, refined by iterative closest points in both
  directions (a similarity: turn, one scale, move).
- Cut: each triangle goes to the segment whose surface lies nearest, smoothed over neighbouring triangles.
- Copies: each segment's reference shape is mapped onto the same segment of every other leg by an affine map (exact
  where the original's corners match one to one, as the shins and feet do; found by closest points where they do not,
  as the shorter middle thighs), and the new segment goes through the same map into that node's own space.
Maps go to classic/meshy/textures/<name>/ (albedo, orm, normal). Writes the built red export; rerun race_built.py."""
import json, os, re, sys
import numpy as np

sys.argv += [None] * 2
classic, model_id, glb_path, name = sys.argv[1:5]
ref = sys.argv[5] or "r1"
turn_only = float(sys.argv[6]) if sys.argv[6] else None

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from compose_overhauled_glb import glb  # noqa: E402

meshes, doc, image = glb(glb_path)
assert len(meshes) == 1, f"one mesh expected, got {list(meshes)}"
gpos, gnrm, guv, gidx, gmat = next(iter(meshes.values()))
axes = np.array([[0, 0, 1], [-1, 0, 0], [0, 1, 0]], float)
P0 = gpos.astype(float) @ axes.T
N0 = gnrm.astype(float) @ axes.T
tris = gidx.reshape(-1, 3)


def matrix(v):
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = v[0:3], v[3:6], v[6:9], v[9:12]
    return m


path = os.path.join(classic, "built", "models", "red", model_id + ".json")
model = json.load(open(path))
nodes = model["rig"]["nodes"]
world = {}


def of(i):
    if i not in world:
        p = nodes[i]["parent"]
        world[i] = (of(p) @ matrix(nodes[i]["transform"])) if 0 <= p < len(nodes) and p != i else matrix(nodes[i]["transform"])
    return world[i]


index = {n["name"]: k for k, n in enumerate(nodes)}
SEGMENTS = ["thigh", "shin", "toe"]
legs = sorted({m.group(1) for n in nodes if (m := re.match(r"(\w+?)_(thigh|shin|toe)$", n["name"]))})
print("legs", legs)


def shown(i):
    return [p for p in nodes[i]["parts"] if p.get("positions")]


def corners(i):
    """The node's original corners in world space, in their stored order."""
    q = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in shown(i)])
    return (of(i) @ np.c_[q, np.ones(len(q))].T).T[:, :3]


def samples(i, per=0.02):
    """Points over the node's surface (world), about every <per> metres."""
    out = []
    for p in shown(i):
        q = np.array(p["positions"]).reshape(-1, 3)
        idx = np.array(p.get("indices") or range(len(q))).reshape(-1, 3)
        for a, b, c in q[idx]:
            n = int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / per) + 1
            for s in range(n + 1):
                for t in range(n + 1 - s):
                    out.append(a + (b - a) * s / n + (c - a) * t / n)
    q = np.array(out)
    return (of(i) @ np.c_[q, np.ones(len(q))].T).T[:, :3]


def nearest(a, b):
    """For each row of a, the index of the nearest row of b and its distance (in chunks)."""
    best_i, best_d = np.empty(len(a), int), np.empty(len(a))
    for s in range(0, len(a), 2048):
        d = ((a[s:s + 2048, None] - b[None]) ** 2).sum(-1)
        best_i[s:s + 2048] = d.argmin(1)
        best_d[s:s + 2048] = np.sqrt(d.min(1))
    return best_i, best_d


def similarity(a, b):
    """Turn, scale and move that best map points a onto b (Umeyama)."""
    ca, cb = a.mean(0), b.mean(0)
    u, s, vt = np.linalg.svd((b - cb).T @ (a - ca))
    d = np.diag([1, 1, np.sign(np.linalg.det(u @ vt))])
    r = u @ d @ vt
    k = (s * np.diag(d)).sum() / ((a - ca) ** 2).sum()
    return k * r, cb - k * r @ ca


# The reference leg, its segments as labelled surface points.
target, label = [], []
for k, seg in enumerate(SEGMENTS):
    s = samples(index[f"{ref}_{seg}"])
    target.append(s)
    label += [k] * len(s)
target, label = np.concatenate(target), np.array(label)
print(f"reference {ref}: {len(target)} surface points")

# Fit the new leg onto it.
lo, hi = target.min(0), target.max(0)
scale0 = np.linalg.norm(hi - lo) / np.linalg.norm(P0.max(0) - P0.min(0))
src = P0[np.unique(tris)]
best = None
for deg in ([turn_only] if turn_only is not None else range(0, 360, 10)):
    t = np.radians(deg)
    rz = np.array([[np.cos(t), -np.sin(t), 0], [np.sin(t), np.cos(t), 0], [0, 0, 1]])
    m = scale0 * rz
    v = (lo + hi) / 2 - m @ ((src.max(0) + src.min(0)) / 2)
    for _ in range(30):
        moved = src @ m.T + v
        i1, d1 = nearest(moved, target)
        i2, d2 = nearest(target, moved)
        a = np.concatenate([src, src[i2]])
        b = np.concatenate([target[i1], target])
        m, v = similarity(a, b)
    moved = src @ m.T + v
    err = nearest(moved, target)[1].mean() + nearest(target, moved)[1].mean()
    if best is None or err < best[0]:
        best = (err, deg, m, v)
err, deg, m, v = best
print(f"fit: turn {deg} deg, scale {np.cbrt(np.linalg.det(m)):.3f}, mean gap {err * 50:.1f} cm")
P = P0 @ m.T + v
N = N0 @ np.linalg.inv(m)  # normals: inverse transpose
N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)

# Cut: each triangle to the nearest segment, then smoothed over neighbours (corners welded by place).
centres = P[tris].mean(1)
lab = label[nearest(centres, target)[0]]
key = {tuple(np.round(p, 4)): k for k, p in enumerate(P)}
weld = np.array([key[tuple(np.round(p, 4))] for p in P])
by_corner = {}
for t, c in enumerate(weld[tris]):
    for x in c:
        by_corner.setdefault(x, []).append(t)
neighbours = [sorted({u for x in c for u in by_corner[x]} - {t}) for t, c in enumerate(weld[tris])]
for _ in range(4):
    new = lab.copy()
    for t, nb in enumerate(neighbours):
        if nb:
            votes = np.bincount(lab[nb], minlength=3)
            if votes.max() > votes[lab[t]] and votes.argmax() != lab[t] and votes.max() >= len(nb) * 0.6:
                new[t] = votes.argmax()
    lab = new
print("triangles per segment:", {s: int((lab == k).sum()) for k, s in enumerate(SEGMENTS)})

# Maps.
folder = f"meshy/textures/{name}"
os.makedirs(os.path.join(classic, folder), exist_ok=True)
material = doc["materials"][gmat]
pbr = material.get("pbrMetallicRoughness", {})
maps = {}
for k_, refm in (("albedo", pbr.get("baseColorTexture")), ("orm", pbr.get("metallicRoughnessTexture")),
                 ("normal", material.get("normalTexture"))):
    if refm is None:
        continue
    data = image(doc["textures"][refm["index"]]["source"])
    file = f"{folder}/{k_}" + (".png" if data[:4] == b"\x89PNG" else ".jpg")
    open(os.path.join(classic, file), "wb").write(data)
    maps[k_] = file


def affine(a, b):
    """The affine map (3x3, move) that best takes points a onto b, least squares."""
    x = np.c_[a, np.ones(len(a))]
    sol = np.linalg.lstsq(x, b, rcond=None)[0]
    return sol[:3].T, sol[3]


def map_segment(seg, leg):
    """Affine map of the reference segment onto the leg's segment, world to world."""
    a, b = originals[f"{ref}_{seg}"], originals[f"{leg}_{seg}"]
    if len(a) == len(b):
        m_, v_ = similarity(a, b)
        if np.abs(a @ m_.T + v_ - b).max() < 0.005:
            return m_, v_, "exact"
    sa, sb = surfaces[f"{ref}_{seg}"], surfaces[f"{leg}_{seg}"]
    found = None
    for flip in ([1, 1, 1], [-1, -1, 1], [-1, 1, -1], [1, -1, -1]):
        # Start from the principal axes of both, then closest points with an affine map.
        ua = np.linalg.svd(sa - sa.mean(0), full_matrices=False)[2]
        ub = np.linalg.svd(sb - sb.mean(0), full_matrices=False)[2]
        if np.linalg.det(ua) < 0:
            ua[2] *= -1
        if np.linalg.det(ub) < 0:
            ub[2] *= -1
        m_ = ub.T @ np.diag(flip) @ ua
        sc = np.sqrt(np.var(sb, 0).sum() / np.var(sa, 0).sum())
        m_ *= sc
        v_ = sb.mean(0) - m_ @ sa.mean(0)
        for _ in range(40):
            moved = sa @ m_.T + v_
            i1 = nearest(moved, sb)[0]
            i2 = nearest(sb, moved)[0]
            m_, v_ = affine(np.concatenate([sa, sa[i2]]), np.concatenate([sb[i1], sb]))
        moved = sa @ m_.T + v_
        e = nearest(moved, sb)[1].mean() + nearest(sb, moved)[1].mean()
        if found is None or e < found[0]:
            found = (e, m_, v_)
    return found[1], found[2], f"closest points, gap {found[0] * 50:.1f} cm"


# Winding as the original's parts turn against their normals (read before they are replaced).
op = np.array(shown(index[f"{ref}_thigh"])[0]["positions"]).reshape(-1, 3, 3)
on = np.array(shown(index[f"{ref}_thigh"])[0]["normals"]).reshape(-1, 3, 3).mean(1)
want = np.sign((np.cross(op[:, 1] - op[:, 0], op[:, 2] - op[:, 0]) * on).sum(1).mean())
originals = {n: corners(index[n]) for n in index if re.search(r"_(thigh|shin|toe)$", n)}
surfaces = {n: samples(index[n], 0.03) for n in originals}

for leg in legs:
    for k, seg in enumerate(SEGMENTS):
        i = index[f"{leg}_{seg}"]
        m_, v_, how = (np.eye(3), np.zeros(3), "reference") if leg == ref else map_segment(seg, leg)
        sel = tris[lab == k]
        used = np.unique(sel)
        remap = -np.ones(len(P), int)
        remap[used] = np.arange(len(used))
        wp = P[used] @ m_.T + v_
        wn = N[used] @ np.linalg.inv(m_)
        inv = np.linalg.inv(of(i))
        lp = (inv @ np.c_[wp, np.ones(len(wp))].T).T[:, :3]
        ln = wn @ of(i)[:3, :3]
        ln /= np.maximum(np.linalg.norm(ln, axis=1, keepdims=True), 1e-9)
        c = remap[sel]
        tri = lp[c]
        facing = np.sign((np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]) * ln[c].mean(1)).sum(1))
        c = np.where((facing != want)[:, None], c[:, [0, 2, 1]], c)
        flat = c.reshape(-1)
        nodes[i]["parts"] = [{
            "diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "",
            "positions": [round(float(x), 5) for x in lp[flat].reshape(-1)],
            "normals": [round(float(x), 4) for x in ln[flat].reshape(-1)],
            "uvs": [round(float(x), 6) for x in guv[used][flat].reshape(-1)],
            "indices": list(range(len(flat))), "maps": maps}]
        print(f"{leg}_{seg}: {len(flat) // 3} triangles ({how})")

rest = []
for j, nd in enumerate(nodes):
    wj = of(j)
    tn = wj[:3, :3] / np.linalg.norm(wj[:3, :3], axis=0)
    for p in nd["parts"]:
        moved = dict(p)
        q = np.array(p["positions"]).reshape(-1, 3)
        moved["positions"] = [round(float(x), 5) for x in (wj @ np.c_[q, np.ones(len(q))].T).T[:, :3].reshape(-1)]
        if p.get("normals"):
            n = np.array(p["normals"]).reshape(-1, 3) @ tn.T
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            moved["normals"] = [round(float(x), 4) for x in n.reshape(-1)]
        rest.append(moved)
model["parts"] = rest
model.setdefault("meshy", {})["legs"] = {"glb": glb_path.replace("\\", "/"), "textures": folder, "reference": ref,
                                         "turn": deg}
json.dump(model, open(path, "w"), separators=(",", ":"))
print("written", path)
