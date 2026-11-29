"""Lays the original's emblem plate onto a remade hull as a decal, after meshy_rig.py, stretch_side.py and shift_upper.py:
the plate's part (by texture) is taken from the classic model, cut into a grid and every grid point is cast along the
plate's normal onto the node's fitted surface, <lift> metres above it, so the plate follows the new hull's bevels
instead of floating flat or sinking in. The part keeps its original texture, so the game still swaps it per race
(logos.dat). Grid cells whose corners miss the hull are left out. The model's rest-pose parts are rebuilt.
With <texture> the decal shows that texture instead (e.g. meshy/textures/wappen/gnt2l1_bt.bmp, the emblem cut out by
cut_emblem.py; a texture not in logos.dat is not swapped, so each race's model names its own).
    python decal_plate.py <model.json> <classic model.json> <node> <texture regex> [grid 24] [lift 0.003] [texture]"""
import json, re, sys
import numpy as np

path, source, name, pattern = sys.argv[1:5]
grid = int(sys.argv[5]) if len(sys.argv) > 5 else 24
lift = float(sys.argv[6]) if len(sys.argv) > 6 else 0.003
texture = sys.argv[7] if len(sys.argv) > 7 else None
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


def to_world(m, q):
    return (m @ np.c_[q, np.ones(len(q))].T).T[:, :3]


i = next(k for k, n in enumerate(nodes) if n["name"] == name)
w, inv = of(i), np.linalg.inv(of(i))
turn = w[:3, :3]
node = nodes[i]
node["parts"] = [p for p in node["parts"] if p.get("maps") or not re.search(pattern, p["texture"])]

classic = json.load(open(source))
cnodes = classic["rig"]["nodes"]
cw = {}


def cof(k):
    if k not in cw:
        p = cnodes[k]["parent"]
        cw[k] = (cof(p) @ matrix(cnodes[k]["transform"])) if 0 <= p < len(cnodes) and p != k else matrix(cnodes[k]["transform"])
    return cw[k]


ci = next(k for k, n in enumerate(cnodes) if n["name"] == name)
plate = next(p for p in cnodes[ci]["parts"] if re.search(pattern, p["texture"]))
P = to_world(cof(ci), np.array(plate["positions"]).reshape(-1, 3))
U = np.array(plate["uvs"]).reshape(-1, 2)
idx = plate.get("indices") or list(range(len(P)))

# The plate as one quad: its four distinct corners, ordered around by the texture coordinates.
corners = {}
for k in idx:
    corners.setdefault(tuple(np.round(U[k], 3)), (P[k], U[k]))
quad = sorted(corners.values(), key=lambda c: np.arctan2(c[1][1] - 0.5, c[1][0] - 0.5))
assert len(quad) == 4, f"plate has {len(quad)} corners"
(a, ua), (b, ub), (c, uc), (d, ud) = quad
normal = np.cross(b - a, d - a)
normal /= np.linalg.norm(normal)
centre = (a + b + c + d) / 4
# Outward: away from the hull's middle.
hull = next(p for p in node["parts"] if p.get("maps"))
H = to_world(w, np.array(hull["positions"]).reshape(-1, 3)).reshape(-1, 3, 3)
HN = (np.array(hull["normals"]).reshape(-1, 3) @ turn.T).reshape(-1, 3, 3)
if normal @ (centre - H.reshape(-1, 3).mean(0)) < 0:
    normal = -normal


def cast(origin, direction):
    """Nearest hit of a ray on the hull: (distance, triangle, barycentric u, v) or None."""
    e1, e2 = H[:, 1] - H[:, 0], H[:, 2] - H[:, 0]
    p = np.cross(direction, e2)
    det = (e1 * p).sum(1)
    ok = np.abs(det) > 1e-12
    inv_det = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = origin - H[:, 0]
    u = (s * p).sum(1) * inv_det
    q = np.cross(s, e1)
    v = (q * direction).sum(1) * inv_det
    t = (e2 * q).sum(1) * inv_det
    hit = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 0)
    if not hit.any():
        return None
    k = np.where(hit, t, np.inf).argmin()
    return t[k], k, u[k], v[k]


reach = 0.4
pos, nrm, uv, ok = {}, {}, {}, {}
for r in range(grid + 1):
    for s in range(grid + 1):
        x, y = s / grid, r / grid
        p = (1 - x) * (1 - y) * a + x * (1 - y) * b + x * y * c + (1 - x) * y * d
        t = (1 - x) * (1 - y) * ua + x * (1 - y) * ub + x * y * uc + (1 - x) * y * ud
        hit = cast(p + normal * reach, -normal)
        uv[r, s] = t
        if hit is None or abs(hit[0] - reach) > reach * 0.9:
            ok[r, s] = False
            continue
        dist, k, bu, bv = hit
        n = (1 - bu - bv) * HN[k, 0] + bu * HN[k, 1] + bv * HN[k, 2]
        n /= np.linalg.norm(n)
        if n @ normal < 0.2:  # a face turned away (a side wall met edge-on): no paint there
            ok[r, s] = False
            continue
        pos[r, s] = p + normal * (reach - dist) + n * lift
        nrm[r, s] = n
        ok[r, s] = True
tris = []
for r in range(grid):
    for s in range(grid):
        q = [(r, s), (r, s + 1), (r + 1, s + 1), (r + 1, s)]
        if all(ok[k] for k in q):
            for tri in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                # Facing out like the plate.
                f = np.cross(pos[tri[1]] - pos[tri[0]], pos[tri[2]] - pos[tri[0]])
                tris.append(tri if f @ normal > 0 else (tri[0], tri[2], tri[1]))
flat = [k for t in tris for k in t]
P2 = np.array([pos[k] for k in flat])
N2 = np.array([nrm[k] for k in flat])
part = {k: v for k, v in plate.items() if k not in ("positions", "normals", "uvs", "indices")}
part["positions"] = [round(v, 5) for v in to_world(inv, P2).reshape(-1)]
part["normals"] = [round(v, 4) for v in (N2 @ np.linalg.inv(turn).T).reshape(-1)]
part["uvs"] = [round(float(v), 6) for k in flat for v in uv[k]]
part["indices"] = list(range(len(flat)))
if texture:
    part["texture"] = texture
node["parts"].append(part)
missed = sum(not v for v in ok.values())
print(f"{name}: plate {part['texture']} laid on as {len(tris)} triangles, {missed} of {(grid + 1) ** 2} grid points off the hull; "
      f"normal {np.round(normal, 2)}, lifted {lift} m")
rest = []
for j, nd in enumerate(nodes):
    wj = of(j)
    tn = wj[:3, :3] / np.linalg.norm(wj[:3, :3], axis=0)
    for p in nd["parts"]:
        moved = dict(p)
        q = np.array(p["positions"]).reshape(-1, 3)
        moved["positions"] = [round(v, 5) for v in to_world(wj, q).reshape(-1)]
        if p.get("normals"):
            n = np.array(p["normals"]).reshape(-1, 3) @ tn.T
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
            moved["normals"] = [round(v, 4) for v in n.reshape(-1)]
        rest.append(moved)
model["parts"] = rest
json.dump(model, open(path, "w"), separators=(",", ":"))
