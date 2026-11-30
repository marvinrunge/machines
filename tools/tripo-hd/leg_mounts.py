"""Leg mounts for a walker whose new legs hang loose beside the hull (the Geo Locator 1, user 2026-11-30: "die beine
schweben lose herum, bräuchten eine Halterung").

Every thigh turns like a ball joint about its pivot (lifts and swings up to 40 degrees in the walk), so the mount is
a ball centred exactly on each pivot: whatever the leg does, the ball stays where the leg turns and nothing opens up.

    python leg_mounts.py <model.json> <out.json> [hub node] [thigh regex]

  - on the hub node (default "hips"): a chamfered twelve-sided drum under the hull reaching past the pivots, so each
    thigh's inner end plugs into its side (painted like the legs), an arm out to each pivot and a gunmetal ball on it;
  - on every thigh (default "_thigh$"): a neck from the ball's centre into the thigh's inner end and a collar ring
    where it leaves the ball, both gunmetal.

Paint comes from plain patches of the textures already on the model (no new maps, so the race colours already made for
them carry over): red paint from the leg's albedo, gunmetal from the hull's. Parts it adds carry "mount": true and are
replaced when it runs again; the model's rest list is rebuilt as fit_legs.py does."""
import json
import re
import sys
import numpy as np

source, out = sys.argv[1], sys.argv[2]
hub_name = sys.argv[3] if len(sys.argv) > 3 else "hips"
thigh_rule = re.compile(sys.argv[4] if len(sys.argv) > 4 else r"_thigh$")
model = json.load(open(source, encoding="utf-8"))
nodes = model["rig"]["nodes"]
index = {n["name"]: i for i, n in enumerate(nodes)}

BALL, ARM, NECK, COLLAR = 0.10, 0.06, 0.05, 0.075
DRUM, DRUM_REACH = (0.84, 0.90, 1.17, 1.25), 0.10   # ring heights (bottom, belly, shoulder, top), reach past the pivots
LEG_TEX, HULL_TEX = "meshy/textures/geo-locator-1-bein", "meshy/textures/geo-locator-1-rumpf"
PAINT = ((0.41, 0.725), (0.495, 0.805), LEG_TEX)      # plain red in the leg's albedo (px 832-1024, 1472-1664)
METAL = ((0.13, 0.285), (0.215, 0.37), HULL_TEX)      # plain gunmetal in the hull's albedo (px 256-448, 576-768)


def matrix(v):
    return np.array([[v[0], v[3], v[6], v[9]], [v[1], v[4], v[7], v[10]], [v[2], v[5], v[8], v[11]], [0, 0, 0, 1]])


world = {}


def of(i):
    if i not in world:
        p = nodes[i]["parent"]
        world[i] = (of(p) @ matrix(nodes[i]["transform"])) if 0 <= p < len(nodes) and p != i else matrix(nodes[i]["transform"])
    return world[i]


for n in nodes:
    n["parts"] = [p for p in n.get("parts", []) if not p.get("mount")]

thighs = [i for i, n in enumerate(nodes) if thigh_rule.search(n["name"])]
hub = index[hub_name]

# Winding as the existing parts turn against their normals.
sample = next(p for p in nodes[thighs[0]]["parts"] if p.get("normals"))
op = np.array(sample["positions"]).reshape(-1, 3, 3)
on = np.array(sample["normals"]).reshape(-1, 3, 3).mean(1)
want = np.sign((np.cross(op[:, 1] - op[:, 0], op[:, 2] - op[:, 0]) * on).sum(1).mean())


class Mesh:
    """Unindexed triangles with a normal per corner and a 0..1 surface coordinate per corner (squeezed into a patch)."""

    def __init__(self):
        self.p, self.n, self.t = [], [], []

    def tri(self, a, b, c, na, nb, nc, ta, tb, tc):
        if np.dot(np.cross(b - a, c - a), na + nb + nc) * want < 0:
            b, c, nb, nc, tb, tc = c, b, nc, nb, tc, tb
        self.p += [a, b, c]
        self.n += [na, nb, nc]
        self.t += [ta, tb, tc]

    def quad(self, a, b, c, d, na, nb, nc, nd, ta, tb, tc, td):
        self.tri(a, b, c, na, nb, nc, ta, tb, tc)
        self.tri(a, c, d, na, nc, nd, ta, tc, td)

    def part(self, to_local, patch):
        (u0, v0), (u1, v1), folder = patch
        p = np.array(self.p)
        lp = (to_local @ np.c_[p, np.ones(len(p))].T).T[:, :3]
        ln = np.array(self.n) @ np.linalg.inv(to_local[:3, :3]).T
        ln /= np.maximum(np.linalg.norm(ln, axis=1, keepdims=True), 1e-9)
        t = np.clip(np.array(self.t), 0, 1)
        uv = np.c_[u0 + t[:, 0] * (u1 - u0), v0 + t[:, 1] * (v1 - v0)]
        return {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "mount": True,
                "positions": [round(float(x), 5) for x in lp.reshape(-1)],
                "normals": [round(float(x), 4) for x in ln.reshape(-1)],
                "uvs": [round(float(x), 6) for x in uv.reshape(-1)],
                "indices": list(range(len(p))),
                "maps": {"albedo": f"{folder}/albedo.jpg", "normal": f"{folder}/normal.png", "orm": f"{folder}/orm.jpg"}}


def frame(axis):
    axis = axis / np.linalg.norm(axis)
    side = np.cross(axis, [0, 0, 1] if abs(axis[2]) < 0.9 else [1, 0, 0])
    side /= np.linalg.norm(side)
    return axis, side, np.cross(axis, side)


def cylinder(mesh, a, b, radius, sides=14, caps=True):
    axis, s, t = frame(b - a)
    ring = [np.cos(2 * np.pi * k / sides) * s + np.sin(2 * np.pi * k / sides) * t for k in range(sides + 1)]
    length = np.linalg.norm(b - a)
    for k in range(sides):
        r0, r1 = ring[k], ring[k + 1]
        u0, u1 = k / sides, (k + 1) / sides
        mesh.quad(a + r0 * radius, a + r1 * radius, b + r1 * radius, b + r0 * radius, r0, r1, r1, r0,
                  (u0, 0), (u1, 0), (u1, length), (u0, length))
        if caps:
            for end, normal in ((a, -axis), (b, axis)):
                mesh.tri(end, end + r0 * radius, end + r1 * radius, normal, normal, normal,
                         (0.5, 0.5), (0.5 + r0 @ s / 2, 0.5 + r0 @ t / 2), (0.5 + r1 @ s / 2, 0.5 + r1 @ t / 2))


def ball(mesh, centre, radius, sides=16, rows=10):
    def at(i, k):
        lat, lon = np.pi * i / rows - np.pi / 2, 2 * np.pi * k / sides
        return np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
    for i in range(rows):
        for k in range(sides):
            d = [at(i, k), at(i, k + 1), at(i + 1, k + 1), at(i + 1, k)]
            uv = [(k / sides, i / rows), ((k + 1) / sides, i / rows), ((k + 1) / sides, (i + 1) / rows), (k / sides, (i + 1) / rows)]
            mesh.quad(*[centre + x * radius for x in d], *d, *uv)


# Pivots in the rest pose, the hub in the middle of them at their height.
pivots = np.array([of(i)[:3, 3] for i in thighs])
centre = pivots.mean(0)
z0 = pivots[:, 2].mean()
order = np.argsort(np.arctan2(*(pivots[:, :2] - centre[:2]).T[::-1]))

paint, metal = Mesh(), Mesh()
# A twelve-sided drum: a corner at every leg (its pivot's distance plus the ring's reach) and one between each pair,
# so each thigh's inner end plugs into the drum's side and stays in it however the leg swings.
angles = np.arctan2(*(pivots[:, :2] - centre[:2]).T[::-1])
radius = np.linalg.norm((pivots - centre)[:, :2], axis=1)
dirs, reach = [], []
for a, b in zip(order, np.roll(order, -1)):
    gap = (angles[b] - angles[a]) % (2 * np.pi)
    dirs += [angles[a], angles[a] + gap / 2]
    reach += [radius[a], (radius[a] + radius[b]) / 2]
dirs, reach = np.array(dirs), np.array(reach)
corner = [np.array([np.cos(a), np.sin(a), 0]) * r for a, r in zip(dirs, reach)]
flat = [np.array([np.cos(a), np.sin(a), 0]) for a in dirs]
rings = [(DRUM[0], -0.06), (DRUM[1], DRUM_REACH), (DRUM[2], DRUM_REACH), (DRUM[3], 0.0)]
loops = [[np.array([centre[0], centre[1], z]) + c + f * extra for c, f in zip(corner, flat)] for z, extra in rings]
for (z0_, _), (z1_, _), l0, l1 in zip(rings, rings[1:], loops, loops[1:]):
    for k in range(len(corner)):
        a, b, c, d = l0[k], l0[(k + 1) % len(corner)], l1[(k + 1) % len(corner)], l1[k]
        normal = np.cross(b - a, d - a)
        normal *= np.sign(normal @ ((a + b + c + d) / 4 - np.r_[centre[:2], (z0_ + z1_) / 2]))
        normal /= np.linalg.norm(normal)
        paint.quad(a, b, c, d, normal, normal, normal, normal, (0, 0), (1, 0), (1, 1), (0, 1))
for loop, up in ((loops[0], -1), (loops[-1], 1)):
    mid = np.mean(loop, 0)
    normal = np.array([0, 0, up], float)
    for k in range(len(loop)):
        a, b = loop[k], loop[(k + 1) % len(loop)]
        flat_uv = [tuple(0.5 + (q - mid)[:2] / (2.2 * max(reach) + 2 * DRUM_REACH)) for q in (mid, a, b)]
        paint.tri(mid, a, b, normal, normal, normal, *flat_uv)
for k in range(len(thighs)):
    inner = np.array([centre[0], centre[1], pivots[k, 2]]) + (pivots[k] - centre) * np.array([0.55, 0.55, 0])
    cylinder(metal, inner, pivots[k], ARM, caps=False)
    ball(metal, pivots[k], BALL)
to_hub = np.linalg.inv(of(hub))
nodes[hub]["parts"] += [paint.part(to_hub, PAINT), metal.part(to_hub, METAL)]

# A neck from each ball into its thigh's inner end, turning with the thigh about the ball's centre.
for i in thighs:
    w = of(i)
    pts = np.vstack([(w @ np.c_[np.array(p["positions"]).reshape(-1, 3), np.ones(len(p["positions"]) // 3)].T).T[:, :3]
                     for p in nodes[i]["parts"]])
    pivot = w[:3, 3]
    dist = np.linalg.norm(pts - pivot, axis=1)
    near = pts[dist <= np.quantile(dist, 0.04)]
    target = near.mean(0)
    axis = target - pivot
    reach = max(np.linalg.norm(axis) + 0.04, BALL + 0.08)
    axis /= np.linalg.norm(axis)
    neck = Mesh()
    cylinder(neck, pivot, pivot + axis * reach, NECK)
    cylinder(neck, pivot + axis * (BALL - 0.025), pivot + axis * (BALL + 0.03), COLLAR)
    nodes[i]["parts"].append(neck.part(np.linalg.inv(w), METAL))
    print(f"{nodes[i]['name']}: neck {reach:.2f} m")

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
json.dump(model, open(out, "w", encoding="utf-8"), separators=(",", ":"))
print(f"hub on {hub_name}, {len(thighs)} balls, written {out}")
