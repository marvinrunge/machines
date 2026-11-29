"""Makes a fitted node symmetric in an export JSON, after meshy_rig.py: its textured part is cut at the world plane
<axis> = 0, the half on the <keep> side (+ or -) stays and is mirrored onto the other; mesh pieces (connected by shared
corners) named by size in <spare> are left as they are, unmirrored (Grunt 1's gun mount, a piece of its own in Tripo's
mesh). The model's rest-pose parts are rebuilt from the nodes.
    python mirror_half.py <in.json> <out.json> <node> <axis> <keep +|-> [<spare piece size> ...]"""
import json, sys
import numpy as np

src, dst, name, axis, keep = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5]
spare_sizes = [int(s) for s in sys.argv[6:]]
sign = 1 if keep == "+" else -1
model = json.load(open(src))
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


def pieces(P):
    """Triangle index lists of the mesh's connected pieces (corners shared by position)."""
    parent = list(range(len(P)))

    def root(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    seen = {}
    for t in range(len(P)):
        for v in P[t]:
            k = tuple(np.round(v, 4))
            if k in seen:
                parent[root(t)] = root(seen[k])
            else:
                seen[k] = t
    out = {}
    for t in range(len(P)):
        out.setdefault(root(t), []).append(t)
    return list(out.values())


def clip(corners):
    """The part of a triangle (list of (pos, normal, uv)) on the kept side of the plane, as a fan of triangles."""
    poly = []
    for k in range(3):
        a, b = corners[k], corners[(k + 1) % 3]
        da, db = sign * a[0][axis], sign * b[0][axis]
        if da >= 0:
            poly.append(a)
        if (da >= 0) != (db >= 0):
            t = da / (da - db)
            poly.append(tuple(a[j] + t * (b[j] - a[j]) for j in range(3)))
    return [[poly[0], poly[k], poly[k + 1]] for k in range(1, len(poly) - 1)]


i = next(k for k, n in enumerate(nodes) if n["name"] == name)
w, inv = of(i), np.linalg.inv(of(i))
turn = w[:3, :3]
part = next(p for p in nodes[i]["parts"] if p.get("maps"))
P = (w @ np.c_[np.array(part["positions"]).reshape(-1, 3), np.ones(len(part["positions"]) // 3)].T).T[:, :3].reshape(-1, 3, 3)
N = (np.array(part["normals"]).reshape(-1, 3) @ turn.T).reshape(-1, 3, 3)
U = np.array(part["uvs"]).reshape(-1, 3, 2)
spared = set()
groups = pieces(P)
for size in spare_sizes:
    group = next(g for g in groups if len(g) == size)
    spared |= set(group)
flip = np.where(np.arange(3) == axis, -1, 1)


def hits(origin, direction, triangles, reach):
    """Whether a ray meets any of the triangles within reach (Moeller-Trumbore, all at once)."""
    a, b, c = triangles[:, 0], triangles[:, 1], triangles[:, 2]
    e1, e2 = b - a, c - a
    p = np.cross(direction, e2)
    det = (e1 * p).sum(1)
    ok = np.abs(det) > 1e-12
    inv_det = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = origin - a
    u = (s * p).sum(1) * inv_det
    q = np.cross(s, e1)
    v = (q * direction).sum(1) * inv_det
    t = (e2 * q).sum(1) * inv_det
    return bool(np.any(ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4) & (t < reach)))


def closest_uv(point, triangles, uvs, distance=False):
    """The texture coordinate of the nearest point on the triangles (Ericson's closest point, one at a time), or with
    distance=True how far that point is."""
    best, best_uv = 1e9, None
    for tri, uv in zip(triangles, uvs):
        a, b, c = tri
        ab, ac, ap = b - a, c - a, point - a
        d1, d2 = ab @ ap, ac @ ap
        bp, cp = point - b, point - c
        d3, d4, d5, d6 = ab @ bp, ac @ bp, ab @ cp, ac @ cp
        va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
        if d1 <= 0 and d2 <= 0:
            w = (1, 0, 0)
        elif d3 >= 0 and d4 <= d3:
            w = (0, 1, 0)
        elif d6 >= 0 and d5 <= d6:
            w = (0, 0, 1)
        elif vc <= 0 and d1 >= 0 and d3 <= 0:
            k = d1 / (d1 - d3); w = (1 - k, k, 0)
        elif vb <= 0 and d2 >= 0 and d6 <= 0:
            k = d2 / (d2 - d6); w = (1 - k, 0, k)
        elif va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0:
            k = (d4 - d3) / ((d4 - d3) + (d5 - d6)); w = (0, 1 - k, k)
        else:
            s = 1 / (va + vb + vc); w = (1 - vb * s - vc * s, vb * s, vc * s)
        q = w[0] * a + w[1] * b + w[2] * c
        d = np.linalg.norm(point - q)
        if d < best:
            best, best_uv = d, w[0] * uv[0] + w[1] * uv[1] + w[2] * uv[2]
    return best if distance else best_uv


# Surface hidden under the spared pieces (Grunt 1's mount covers its hull's side) has no real paint; mirrored it would
# show as a smudge, so the mirrored copy of it takes its colours from the far side's own surface nearest to it.
NEAR = 0.1
spare_tris = P[sorted(spared)] if spared else np.zeros((0, 3, 3))
far = [t for t in range(len(P)) if t not in spared and sign * P[t].mean(0)[axis] < 0]
far_tris, far_uvs = P[far], U[far]
tris, borrowed = [], 0
for t in range(len(P)):
    corners = [(P[t][k], N[t][k], U[t][k]) for k in range(3)]
    if t in spared:
        tris.append(corners)
        continue
    normal = np.cross(P[t][1] - P[t][0], P[t][2] - P[t][0])
    normal /= max(np.linalg.norm(normal), 1e-12)
    # Hidden: looking out along its normal it meets a spared piece, or one lies within NEAR of its middle.
    hidden = len(spare_tris) and (hits(P[t].mean(0) + normal * 1e-3, normal, spare_tris, 0.5)
                                  or sign * P[t].mean(0)[axis] > 0 and closest_uv(P[t].mean(0), spare_tris, U[sorted(spared)], True) < NEAR)
    for c in clip(corners):
        tris.append(c)
        mirrored = [(c[k][0] * flip, c[k][1] * flip, c[k][2]) for k in (0, 2, 1)]
        if hidden:
            mirrored = [(m[0], m[1], closest_uv(m[0], far_tris, far_uvs)) for m in mirrored]
            borrowed += 1
        tris.append(mirrored)
print(f"{borrowed} mirrored triangles took their paint from the far side")
pos = np.array([c[0] for t in tris for c in t])
nrm = np.array([c[1] for t in tris for c in t])
nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
part["positions"] = [round(v, 5) for v in (inv @ np.c_[pos, np.ones(len(pos))].T).T[:, :3].reshape(-1)]
part["normals"] = [round(v, 4) for v in (nrm @ np.linalg.inv(turn).T).reshape(-1)]
part["uvs"] = [round(float(v), 6) for t in tris for c in t for v in c[2]]
part["indices"] = list(range(len(pos)))
print(f"{name}: {len(P)} triangles -> {len(tris)}; {len(spared)} kept as they are; extent along axis "
      f"{pos[:, axis].min():.3f} .. {pos[:, axis].max():.3f}")
rest = []
for j, node in enumerate(nodes):
    wj = of(j)
    t = wj[:3, :3] / np.linalg.norm(wj[:3, :3], axis=0)
    for p in node["parts"]:
        moved = dict(p)
        q = np.array(p["positions"]).reshape(-1, 3)
        moved["positions"] = [round(c, 5) for c in (wj @ np.c_[q, np.ones(len(q))].T).T[:, :3].reshape(-1)]
        if p.get("normals"):
            n = np.array(p["normals"]).reshape(-1, 3) @ t.T
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            moved["normals"] = [round(c, 4) for c in n.reshape(-1)]
        rest.append(moved)
model["parts"] = rest
json.dump(model, open(dst, "w"), separators=(",", ":"))
