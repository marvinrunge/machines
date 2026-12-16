"""The contours of a track's outer side plate worked into its mesh (user 2026-12-17 on the Grunt 3: "die Konturen der
Aussenkappe der Ketten etwas ins Mesh einfliessen lassen"; details are geometry, not paint): the wheel's ring with its
overlapping plates, the dish inside it, the disc with its slot, the hub and its cap, the pocket with its ribs, and the
step between the front and the rear plate. Only the outer plate, the one seen; the inner one stays flat.
    blender -b --factory-startup --python-exit-code 1 -P sculpt_skirts.py -- <classic> <id> <texture name> [inset]
Run it after paint_skirts.py, whose UVs it keeps: style/skirts/<texture name>.json holds the contours in the picture's
own pixels, so shape and paint lie on each other. The picture is cut along all contours; every field has a height over
the plate, and where two fields differ a steep wall stands between them, its foot FOOT pixels out so that it has paint.
The plate's rim stays where it is, at the belt, unless an [inset] in metres draws both plates in all round with their
paint, so that more of the belt's edge shows (user, same day: "etwas kleiner ... nur ganz bisschen"; 0.035). Changes the red built export; run race_built.py after it."""
import json, math, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

classic, model_id, name = sys.argv[sys.argv.index("--") + 1:][:3]
inset = float((sys.argv[sys.argv.index("--") + 1:] + [0] * 4)[3])
here = os.path.dirname(os.path.abspath(__file__))
shape = json.load(open(os.path.join(here, "style", "skirts", name + ".json")))
W, H = 1024, 512
FOOT = 3.0
RING, TOOTH = 0.030, 0.007      # the ring over the plate, and every other of its plates over the next
DISC, SLOT = -0.030, -0.050     # against the wheel's own plane
HUB, CAP = 0.015, 0.050
POCKET, RIB = -0.050, -0.012    # against the plate
REAR = 0.012                    # the rear plate over the front one
SMOOTH = math.cos(math.radians(32))


def ellipse(e, n, turn=0.0):
    return [(e[0] + e[2] * math.sin(2 * math.pi * (k + turn) / n), e[1] - e[3] * math.cos(2 * math.pi * (k + turn) / n)) for k in range(n)]


def inside(poly, x, y):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
            hit = not hit
    return hit


def clip_line(a, b, poly):
    """The part of the line a-b (drawn on beyond both) inside the polygon: where it enters near a and leaves near b."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    ts = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        p, e = np.array(p, float), np.array(q, float) - np.array(p, float)
        det = d[0] * -e[1] + d[1] * e[0]
        if abs(det) < 1e-9:
            continue
        r = p - a
        t, s = (r[0] * -e[1] + r[1] * e[0]) / det, (d[0] * r[1] - d[1] * r[0]) / det
        if 0 <= s <= 1:
            ts.append(t)
    t0, t1 = min(ts, key=abs), min(ts, key=lambda t: abs(t - 1))
    return tuple(a + d * t0), tuple(a + d * t1)


outer, inner = [tuple(p) for p in shape["outer"]], [tuple(p) for p in shape["inner"]]
pocket = [tuple(p) for p in shape["pocket"]]
slot = [tuple(p) for p in shape["slot"]]
disc, hub, cap = ellipse(shape["disc"], 18), ellipse(shape["hub"], 16), ellipse(shape["cap"], 12)
ribs = []
for a, b, c, d in shape["ribs"]:
    (p, q), (s, r) = clip_line(a, b, pocket), clip_line(d, c, pocket)
    ribs.append([p, q, r, s])
first, last = shape["seam"]["behind"]
teeth = [[outer[k], outer[(k + 1) % len(outer)], inner[(k + 1) % len(inner)], inner[k]] for k in range(len(outer))]

path = os.path.join(classic, "built", "models", "red", model_id + ".json")
model = json.load(open(path))
first_part, count = {}, 0   # where each node's parts stand in the rest pose's list
for node in model["rig"]["nodes"]:
    first_part[node["name"]] = count
    count += len(node["parts"])
assert count == len(model["parts"]), "the rest pose does not hold the nodes' parts in order"


def world(i):
    m = np.eye(4)
    while i >= 0:
        node = model["rig"]["nodes"][i]
        t = np.array(node["transform"], float).reshape(4, 3)
        here_ = np.eye(4); here_[:3, :3] = t[:3].T; here_[:3, 3] = t[3]
        m = here_ @ m
        i = node["parent"] if node["parent"] != i else -1
    return m


def sculpt(part, sign):
    """The part's plate on the side <sign> of y, anew; the other one as it is."""
    P = np.array(part["positions"]).reshape(-1, 3)[part["indices"]].reshape(-1, 3, 3)
    N = np.array(part["normals"]).reshape(-1, 3)[part["indices"]].reshape(-1, 3, 3)
    U = np.array(part["uvs"]).reshape(-1, 2)[part["indices"]].reshape(-1, 3, 2)
    side = P[:, :, 1].mean(1) * sign > 0
    flat, pu = P[side], U[side] * [W, H]
    A = np.concatenate([pu.reshape(-1, 2), np.ones((len(pu) * 3, 1))], 1)
    to_xz = np.linalg.lstsq(A, flat.reshape(-1, 3)[:, [0, 2]], rcond=None)[0]

    def plate(x, y):
        """How far out the flat plate lies at a pixel: on its triangle, else on the nearest."""
        best, value = -9e9, 0
        for t, p in zip(pu, flat):
            m = np.array([[t[0][0], t[1][0], t[2][0]], [t[0][1], t[1][1], t[2][1]], [1, 1, 1]])
            b = np.linalg.solve(m, [x, y, 1])
            if b.min() > best:
                best, value = b.min(), float(b @ (p[:, 1] * sign))
        return value

    edges = {}
    for t in pu:   # the outline: the edges only one triangle has
        for a, b in ((0, 1), (1, 2), (2, 0)):
            k = tuple(sorted((tuple(t[a].round(2)), tuple(t[b].round(2)))))
            edges[k] = edges.get(k, 0) + 1
    chain = [k for k, n in edges.items() if n == 1]
    rim = list(chain.pop(0))
    while chain:
        k = next(k for k in chain if rim[-1] in k)
        chain.remove(k)
        rim.append(k[1] if k[0] == rim[-1] else k[0])
    rim = rim[:-1]

    def rim_distance(x, y):
        best = 9e9
        for (ax, ay), (bx, by) in zip(rim, rim[1:] + rim[:1]):
            t = min(max(((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2), 0), 1)
            best = min(best, math.hypot(x - ax - t * (bx - ax), y - ay - t * (by - ay)))
        return best

    fit = np.array([[x, y, 1, plate(x, y)] for x, y in inner])
    plane = np.linalg.lstsq(fit[:, :3], fit[:, 3], rcond=None)[0]
    wheel = lambda x, y: float(plane @ [x, y, 1])
    half = lambda x, y: max((wheel(x, y) + plate(x, y)) / 2, plate(x, y))   # the ring leans half way to the wheel's plane

    top, bottom = shape["seam"]["top"], shape["seam"]["bottom"]
    rear_side = [tuple(top[0]), tuple(top[1])] + pocket[first + 2:last + 1] + [tuple(p) for p in bottom] + [(W, H), (W, 0)]
    behind = lambda x, y: inside(rear_side, x, y)

    def region(x, y):
        if not inside(rim, x, y):
            return "out"
        if inside(outer, x, y):
            if inside(cap, x, y):
                return "cap"
            if inside(hub, x, y):
                return "hub"
            if inside(disc, x, y):
                return "slot" if inside(slot, x, y) else "disc"
            for k, t in enumerate(teeth):
                if inside(t, x, y):
                    return "tooth%d" % (k % 2)
            return "dish"
        if inside(pocket, x, y):
            return "rib" if any(inside(r, x, y) for r in ribs) else "pocket"
        return "rear" if behind(x, y) else "front"

    def height(kind, x, y):
        if kind in ("tooth0", "tooth1"):
            return half(x, y) + RING + TOOTH * (kind == "tooth1")
        if kind == "dish":   # from just under the ring's inner edge down to the disc
            r = math.hypot((x - shape["disc"][0]) / shape["disc"][2], (y - shape["disc"][1]) / shape["disc"][3])
            s = min(max((r - 1) / 0.22, 0), 1)
            return (wheel(x, y) + DISC - 0.012) * (1 - s) + (half(x, y) + RING - 0.012) * s
        if kind in ("disc", "slot"):
            return wheel(x, y) + (DISC if kind == "disc" else SLOT)
        if kind in ("hub", "cap"):
            r = math.hypot((x - shape["hub"][0]) / shape["hub"][2], (y - shape["hub"][1]) / shape["hub"][3])
            return wheel(x, y) + (CAP + 0.006 if kind == "cap" else HUB + (CAP - HUB) * min(max((1 - r) / 0.42, 0), 1))
        add = {"pocket": POCKET, "rib": RIB, "rear": REAR, "front": 0, "out": 0}[kind]
        if kind == "rear":
            add *= min(rim_distance(x, y) / 15, 1)
        return plate(x, y) + add

    loops = [rim, outer, inner, disc, hub, cap, slot, pocket] + ribs
    points, lines = [], []
    for loop in loops:
        start = len(points)
        points += loop
        lines += [(start + k, start + (k + 1) % len(loop)) for k in range(len(loop))]
    for pair in [tuple(top), tuple(bottom)] + [(outer[k], inner[k]) for k in range(len(outer))]:
        lines.append((len(points), len(points) + 1))
        points += [tuple(p) for p in pair]
    verts, _, faces, *_ = delaunay_2d_cdt([Vector(p) for p in points], lines, [], 0, 0.6)
    verts = [(v.x, v.y) for v in verts]
    tris, kinds = [], []
    for f in faces:
        (ax, ay), (bx, by), (cx, cy) = (verts[i] for i in f)
        if abs((bx - ax) * (cy - ay) - (by - ay) * (cx - ax)) < 0.2:
            continue
        kind = region((ax + bx + cx) / 3, (ay + by + cy) / 3)
        if kind != "out":
            tris.append(tuple(f)); kinds.append(kind)
    place = lambda x, y, h: np.array([*(np.array([x, y, 1]) @ to_xz), 0])[[0, 2, 1]] + [0, sign * h, 0]
    out = []   # (3 corners, 3 uvs, the way it faces)
    for t, kind in zip(tris, kinds):
        out.append(([place(*verts[i], height(kind, *verts[i])) for i in t], [verts[i] for i in t], np.array([0, sign, 0])))
    by_edge = {}
    for t, kind in zip(tris, kinds):
        for k in range(3):
            by_edge.setdefault(tuple(sorted((t[k], t[(k + 1) % 3]))), []).append((kind, t))
    walls, push = [], {}
    for (i, j), sides in by_edge.items():
        if len(sides) == 1:
            sides = sides + [("out", None)]
        (ka, ta), (kb, tb) = sides[:2]
        if ka == kb:
            continue
        ha, hb = ([height(k, *verts[v]) for v in (i, j)] for k in (ka, kb))
        if max(abs(ha[0] - hb[0]), abs(ha[1] - hb[1])) < 0.002:
            continue
        if sum(ha) < sum(hb):
            ka, kb, ta, tb = kb, ka, tb, ta
        d = np.array(verts[j]) - verts[i]
        away = np.array([d[1], -d[0]]) / np.linalg.norm(d)
        other = (np.mean([verts[v] for v in ta], 0) if ta else -np.mean([verts[v] for v in tb], 0) + 2 * np.array(verts[i])) - verts[i]
        if away @ other > 0:
            away = -away
        walls.append((i, j, ka, kb, away))
        for v in (i, j):
            push.setdefault((v, ka), []).append(away)
    for i, j, ka, kb, away in walls:
        low, high, low_uv, high_uv = [], [], [], []
        for v in (i, j):
            x, y = verts[v]
            m = np.mean(push[(v, ka)], 0)
            m = m / max(np.linalg.norm(m), 0.5) if kb != "out" else m * 0
            fx, fy = x + m[0] * FOOT, y + m[1] * FOOT
            high.append(place(x, y, height(ka, x, y))); high_uv.append((x, y))
            low.append(place(fx, fy, min(height(kb, fx, fy), height(ka, x, y)))); low_uv.append((fx, fy))
        facing = np.array([*(np.array([*away, 0]) @ to_xz), 0])[[0, 2, 1]]
        facing = facing / np.linalg.norm(facing) + [0, sign * 0.3, 0]
        out.append(([high[0], high[1], low[1]], [high_uv[0], high_uv[1], low_uv[1]], facing))
        out.append(([high[0], low[1], low[0]], [high_uv[0], low_uv[1], low_uv[0]], facing))
    newP, newU, newN = [], [], []
    for corners, uv, facing in out:
        n = np.cross(corners[1] - corners[0], corners[2] - corners[0])
        if np.linalg.norm(n) < 1e-7:
            continue
        if n @ facing < 0:
            corners, uv, n = corners[::-1], uv[::-1], -n
        newP.append(corners); newU.append(uv); newN.append(n)
    newP, newU, newN = np.array(newP), np.array(newU) / [W, H], np.array(newN)
    unit = newN / np.linalg.norm(newN, axis=1, keepdims=True)
    at = {}
    for f, c in enumerate(newP):
        for p in c:
            at.setdefault(tuple(p.round(4)), []).append(f)
    soft = np.array([[sum(newN[g] for g in set(at[tuple(p.round(4))]) if unit[g] @ unit[f] > SMOOTH) for p in c] for f, c in enumerate(newP)])
    soft /= np.linalg.norm(soft, axis=-1, keepdims=True)
    allP, allN, allU = (np.concatenate(x).reshape(-1, k) for x, k in (((P[~side], newP), 3), ((N[~side], soft), 3), ((U[~side], newU), 2)))
    kinds_ = {k: kinds.count(k) for k in sorted(set(kinds))}
    print(f"  {len(flat)} -> {len(newP)} triangles ({len(walls)} walls), y to {np.abs(newP[..., 1]).max():.3f} m (was {np.abs(flat[..., 1]).max():.3f}); {kinds_}")
    return allP, allN, allU, np.arange(len(allP))  # every triangle its own corners, as the game reads them


for i, node in enumerate(model["rig"]["nodes"]):
    if not node["name"].endswith("_trs"):
        continue
    part = node["parts"][0]
    assert not part.get("sculpted"), "sculpted already; start again from belt_overhauled.py"
    m = world(i)
    print(node["name"])
    p, n, u, index = sculpt(part, 1 if m[1, 3] > 0 else -1)
    lo, hi = p.min(0), p.max(0)
    for k in (0, 2):
        p[:, k] = (lo[k] + hi[k]) / 2 + (p[:, k] - (lo[k] + hi[k]) / 2) * (1 - 2 * inset / (hi[k] - lo[k]))
    flat = lambda a: np.round(a, 6).ravel().tolist()
    part.update(positions=flat(p), normals=flat(n), uvs=flat(u), indices=index.tolist(), sculpted=True)
    old = np.array(model["parts"][first_part[node["name"]]]["positions"]).reshape(-1, 3)
    made = p @ m[:3, :3].T + m[:3, 3]
    assert np.abs(old.min(0)[[0, 2]] - made.min(0)[[0, 2]]).max() < 0.02 + inset, "the rest pose does not match the node"
    model["parts"][first_part[node["name"]]].update(positions=flat(made), normals=flat(n @ m[:3, :3].T), uvs=flat(u), indices=index.tolist())
json.dump(model, open(path, "w"), separators=(",", ":"))
print("written", path, sum(len(p["indices"]) // 3 for p in model["parts"]), "triangles")
