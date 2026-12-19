"""The Reaper's pelvis with the original's six corners (user 2026-12-17: "der Reaper-Rumpf sollte eigentlich 6eckig
sein"): Tripo had made the slab under the neck, a hexagon with a corner to the front and one to the back, a rectangle.
The neck of the fitted piece stays, cut off just over the slab; slab and inverted pyramid are built anew to the
original's outline, with a bevelled rim band and a raised plate on each of the six faces.
    python hex_pelvis.py <built.json in> <built.json out> <texture folder>      (any Python 3, no numpy needed)
The new part takes the maps of meshy/textures/<texture folder>; a first flat albedo.png is written by repaint_views'
sheet (--flat), the real one by its repaint."""
import json, math, sys

source, target, name = sys.argv[1:4]
FRONT, SIDE_X, SIDE_Y = 1.17, 0.53, 0.955  # the original slab's corners (the Overhauled one's outline)
CY = -0.015
TOP, TIP = 0.42, -0.62
SPAN = 5.0  # the map's width in the model's units

add = lambda a, b: [x + y for x, y in zip(a, b)]
sub = lambda a, b: [x - y for x, y in zip(a, b)]
mul = lambda a, f: [x * f for x in a]
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
cross = lambda a, b: [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
unit = lambda a: mul(a, 1 / math.sqrt(dot(a, a)))
mix = lambda a, b, t: add(mul(a, 1 - t), mul(b, t))

data = json.load(open(source, encoding="utf-8"))
hip = next(n for n in data["rig"]["nodes"] if n["name"] == "hip")
old = hip["parts"][0]


def neck(part):
    """The part's triangles over the slab, cut at its top."""
    out = {"positions": [], "normals": [], "uvs": []}
    P, N, U = part["positions"], part["normals"], part["uvs"]
    for t in range(len(P) // 9):
        poly = [(P[(t * 3 + c) * 3:(t * 3 + c) * 3 + 3], N[(t * 3 + c) * 3:(t * 3 + c) * 3 + 3], U[(t * 3 + c) * 2:(t * 3 + c) * 2 + 2])
                for c in range(3)]
        cut = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            da, db = a[0][2] - (TOP - 0.004), b[0][2] - (TOP - 0.004)
            if da >= 0:
                cut.append(a)
            if da * db < 0:
                cut.append(tuple(mix(x, y, da / (da - db)) for x, y in zip(a, b)))
        if len(cut) < 3 or any(abs(v[0][0]) > 0.72 or abs(v[0][1]) > 0.66 for v in cut):
            continue
        for k in range(1, len(cut) - 1):
            for v in (cut[0], cut[k], cut[k + 1]):
                out["positions"] += v[0]
                out["normals"] += v[1]
                out["uvs"] += v[2]
    return out


tris = []  # (corners, uvs)


def face(points, uvs, out):
    """A flat polygon as a fan, wound to look along out."""
    n = cross(sub(points[1], points[0]), sub(points[2], points[0]))
    if dot(n, out) < 0:
        points, uvs = points[::-1], uvs[::-1]
    for k in range(1, len(points) - 1):
        tris.append(([points[0], points[k], points[k + 1]], [uvs[0], uvs[k], uvs[k + 1]]))


def ring(s, z):
    return [[x * s, CY + y * s, z] for x, y in ((FRONT, 0), (SIDE_X, SIDE_Y), (-SIDE_X, SIDE_Y), (-FRONT, 0), (-SIDE_X, -SIDE_Y), (SIDE_X, -SIDE_Y))]


lid, edge, low, under = ring(0.95, TOP), ring(1, TOP - 0.05), ring(1, TOP - 0.14), ring(0.93, TOP - 0.17)
tip = [0, CY, TIP]
face(lid, [[(p[0] + 1.25) / SPAN, (p[1] + 1.05) / SPAN] for p in lid], [0, 0, 1])
for k in range(6):
    n = (k + 1) % 6
    middle = mix(edge[k], edge[n], 0.5)
    out = [middle[0], middle[1] - CY, 0]
    # the rim: bevel, band, underside, one strip of the map
    width = math.dist(edge[k], edge[n])
    u0, v = 2.6, 0.08 + k * 0.32
    for a, b, look in ((lid, edge, add(out, [0, 0, 1])), (edge, low, out), (low, under, [0, 0, -1])):
        height = math.dist(mix(a[k], a[n], 0.5), mix(b[k], b[n], 0.5))
        at = lambda p, w: [(u0 + width / 2 + dot(sub(p, middle), unit(sub(edge[n], edge[k])))) / SPAN, w / SPAN]
        face([a[k], a[n], b[n], b[k]], [at(a[k], v), at(a[n], v), at(b[n], v + height), at(b[k], v + height)], look)
        v += height
    # the pyramid's face with a raised plate
    A, B = under[k], under[n]
    along = unit(sub(B, A))
    normal = unit(cross(along, sub(tip, A)))
    if dot(normal, out) < 0:
        normal = mul(normal, -1)
    down = unit(sub(tip, mix(A, B, 0.5)))
    down = unit(sub(down, mul(along, dot(down, along))))
    tall = dot(sub(tip, A), down)
    ox, oy = 0.08 + (k % 3) * 1.45 + 0.65, 2.15 + (k // 3) * 1.4
    flat = lambda p: [(ox + dot(sub(p, mix(A, B, 0.5)), along)) / SPAN, (oy + dot(sub(p, A), down)) / SPAN]
    at = lambda s, t: mix(mix(A, B, s), tip, t)  # s along the rim, t down to the tip
    foot = [at(0.10, 0.09), at(0.90, 0.09), at(0.82, 0.68), at(0.18, 0.68)]
    centre = mul([sum(p[i] for p in foot) for i in range(3)], 0.25)
    head = [add(mix(p, centre, 0.09), mul(normal, 0.04)) for p in foot]
    corner = [A, B, tip]
    for polygon in ([A, B, foot[1], foot[0]], [B, tip, foot[2], foot[1]], [tip, A, foot[0], foot[3]], [tip, foot[3], foot[2]], head):
        face(polygon, [flat(p) for p in polygon], normal)
    for i in range(4):
        j = (i + 1) % 4
        side = sub(mix(foot[i], foot[j], 0.5), centre)
        polygon = [foot[i], foot[j], head[j], head[i]]
        face(polygon, [flat(p) for p in polygon], add(side, mul(normal, 0.2)))

new = {"positions": [], "normals": [], "uvs": []}
for points, uvs in tris:
    n = unit(cross(sub(points[1], points[0]), sub(points[2], points[0])))
    for p, uv in zip(points, uvs):
        new["positions"] += [round(x, 5) for x in p]
        new["normals"] += [round(x, 4) for x in n]
        new["uvs"] += [round(x, 6) for x in uv]
kept = neck(old)
rest = {k: v for k, v in old.items() if k not in ("positions", "normals", "uvs", "indices", "maps")}
folder = f"meshy/textures/{name}"
hip["parts"] = [
    {**rest, **kept, "indices": list(range(len(kept["positions"]) // 3)), "maps": old["maps"]},
    {**rest, **new, "indices": list(range(len(new["positions"]) // 3)),
     "maps": {"albedo": f"{folder}/albedo.jpg", "orm": f"{folder}/orm.jpg", "normal": f"{folder}/normal.jpg"}}]
json.dump(data, open(target, "w", encoding="utf-8"), separators=(",", ":"))
total = sum(len(p["positions"]) // 9 for n in data["rig"]["nodes"] for p in n.get("parts") or [])
print(f"neck {len(kept['positions']) // 9}, pelvis {len(tris)} (was {len(old['positions']) // 9}); the machine {total} triangles")
