"""The contours of a track's outer side plate worked into its mesh, for any plate (user 2026-12-17/18: the plates'
contours as geometry; every track plate of the game is made so once, skill hd-ueberholung): the plate's own drawing
(paint_skirts.py) is cut along polygons, rectangles, ellipses and rows of slats written in
style/skirts/<texture name>.json, in the pixels of its 1024x512 albedo, each field at its own height over the plate in
metres (raised plates +, grilles and slots -), steep walls between them. A later field lies on an earlier one. Only the
outer plate is sculpted; the inner one stays flat. sculpt_skirts.py is the Grunt 3's own version with its wheel.
    blender -b --factory-startup --python-exit-code 1 -P sculpt_fields.py -- <classic> <id> <texture name> [inset]
Run it after paint_skirts.py. Changes the red built export; run race_built.py after it."""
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
SMOOTH = math.cos(math.radians(32))


def ellipse(e, n=20):
    return [(e[0] + e[2] * math.sin(2 * math.pi * k / n), e[1] - e[3] * math.cos(2 * math.pi * k / n)) for k in range(n)]


def rect(r):
    x0, y0, x1, y1 = r
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def inside(poly, x, y):
    hit = False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        if (ay > y) != (by > y) and x < ax + (y - ay) / (by - ay) * (bx - ax):
            hit = not hit
    return hit



def loops_of(field):
    """A field's outline: "poly", "rect" or "ellipse"; "slats" makes a row of rectangles inside its "rect"."""
    if "poly" in field:
        return [[tuple(p) for p in field["poly"]]]
    if "ellipse" in field:
        return [ellipse(field["ellipse"], field.get("sides", 20))]
    return [rect(field["rect"])]


fields = []   # (outline, height) back to front
for field in shape["fields"]:
    for loop in loops_of(field):
        fields.append((loop, field["height"]))
    if "slats" in field:
        x0, y0, x1, y1 = field["rect"]
        n, along, width, h = field["slats"]["count"], field["slats"]["along"], field["slats"]["width"], field["slats"]["height"]
        for k in range(n):
            c = (k + 0.5) / n
            if along == "x":   # slats lying along x, one under the other
                y = y0 + (y1 - y0) * c
                fields.append((rect([x0 + 3, y - width / 2, x1 - 3, y + width / 2]), h))
            else:
                x = x0 + (x1 - x0) * c
                fields.append((rect([x - width / 2, y0 + 3, x + width / 2, y1 - 3]), h))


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


    def region(x, y):
        if not inside(rim, x, y):
            return "out"
        kind = "plate"
        for k, (loop, _) in enumerate(fields):
            if inside(loop, x, y):
                kind = k
        return kind

    def height(kind, x, y):
        return plate(x, y) + (0 if kind in ("plate", "out") else fields[kind][1])

    loops = [rim] + [loop for loop, _ in fields]
    points, lines = [], []
    for loop in loops:
        start = len(points)
        points += loop
        lines += [(start + k, start + (k + 1) % len(loop)) for k in range(len(loop))]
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
    print(f"  {len(flat)} -> {len(newP)} triangles ({len(walls)} walls), y to {np.abs(newP[..., 1]).max():.3f} m (was {np.abs(flat[..., 1]).max():.3f})")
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
