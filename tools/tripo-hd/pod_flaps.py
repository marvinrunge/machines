"""Flaps all round a hover pod, hung from its widest edge (user 2026-12-20: "lasse die klappen bei den düsen über die
ganze breite gehen und an der mesh kante positioniert und alle seiten"). Replaces the flaps of flaps_knight.py.

Each side of the pod's widest outline gets a row of plates side by side over its whole length, hinged at that edge and
hanging to the old flaps' lowest point. Every plate is a rig node of its own under the pod, its origin on the hinge,
its x axis along the hinge, y outward and z up; the rig lists them under "flaps", and RigView swings them like
pendulums from how their hinges move (starting, braking, turning, the hover bob).
    blender -b --python-exit-code 1 -P pod_flaps.py -- <model.json in> <model.json out> [pod node,...] [--bottom z] [--lean]
--lean bevels only the outer face's rim (20 triangles a plate instead of 44), for a machine at its triangle limit.
Run flat_parts.py on the result afterwards."""
import json, math, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
src, dst = a[0], a[1]
pods = (a[2] if len(a) > 2 and not a[2].startswith("--") else "r_hv,l_hv").split(",")
BOTTOM = float(a[a.index("--bottom") + 1]) if "--bottom" in a else None
LEAN = "--lean" in a
T, BEVEL, GAP, OUT, SPLAY, WIDTH = 0.04, 0.01, 0.025, 0.015, 0.05, 0.9
# Trapezoids like the Commander 5's flaps: the foot is TAPER of the top wide. At most MOST per side. The stripes are
# twice as wide as with one texture per 0.6 m plate (user 2026-12-20: "die Hälfte der Streifen"): TEX m per texture.
TAPER, MOST, TEX = 0.55, 3, 1.2
MAPS = {k: f"meshy/textures/administrator-5-commander-hv-flaps/{v}" for k, v in
        (("albedo", "albedo.png"), ("orm", "orm.png"), ("normal", "normal.png"))}

model = json.load(open(src))
rig = model["rig"]
nodes = rig["nodes"]


def is_flap_part(p):
    return bool(p.get("maps")) and "hv-flaps" in p["maps"]["albedo"]


# A rerun starts from the pods alone: earlier flap nodes go (they are the last nodes, nothing animates them).
old = set(rig.get("flaps", []))
low_old = []
for k in sorted(old, reverse=True):
    for p in nodes[k]["parts"]:
        q = np.array(p["positions"]).reshape(-1, 3)
        low_old.append(q[:, 2].min() + nodes[k]["transform"][11])  # flap parts sit in hinge space
    assert k == len(nodes) - 1, "flap nodes are expected at the end"
    nodes.pop()
rig["flaps"] = []


def plate(w, h, t):
    """A trapezoid plate in hinge space: x along the hinge (-w/2..w/2 at the top, TAPER of that at the foot), hanging down to -h, splayed out by SPLAY at the foot,
    t thick inward from its outer face; bevelled. Triangles (positions, normals, uvs)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    b = w * TAPER
    corners = [(-w / 2, OUT, 0), (w / 2, OUT, 0), (b / 2, OUT + SPLAY, -h), (-b / 2, OUT + SPLAY, -h)]
    a, ab, v = min(1, w / TEX) / 2, min(1, w / TEX) * TAPER / 2, 0.02 + min(0.97, h / TEX)
    uvs = [(0.5 - a, 0.02), (0.5 + a, 0.02), (0.5 + ab, v), (0.5 - ab, v)]
    vs = [bm.verts.new(c) for c in corners]
    f = bm.faces.new(vs)
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    for loop in f.loops:
        k = vs.index(loop.vert)
        loop[uv].uv = uvs[k]
    n = f.normal.copy()
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=-n * t, verts=[e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    rims = [e for e in bm.edges if len(e.link_faces) == 2 and abs(e.link_faces[0].normal.dot(e.link_faces[1].normal)) < 0.7]
    if LEAN:
        front = max(bm.faces, key=lambda g: g.normal.y)
        rims = [e for e in rims if front in e.link_faces]
    bmesh.ops.bevel(bm, geom=rims, offset=BEVEL, segments=1, affect="EDGES", clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    P, N, U = [], [], []
    for f in bm.faces:
        for loop in f.loops:
            P.append(tuple(loop.vert.co)); N.append(tuple(f.normal)); U.append(tuple(loop[uv].uv))
    bm.free()
    return P, N, U


report, total = [], 0
for name in pods:
    i = next(k for k, nd in enumerate(nodes) if nd["name"] == name)
    pod = nodes[i]
    look = next((p for p in pod["parts"] if is_flap_part(p)), pod["parts"][0])
    for p in pod["parts"]:
        if is_flap_part(p):
            low_old.append(np.array(p["positions"]).reshape(-1, 3)[:, 2].min())
    pod["parts"] = [p for p in pod["parts"] if not is_flap_part(p)]
    q = np.vstack([np.array(p["positions"]).reshape(-1, 3) for p in pod["parts"]])
    # The widest level: the 5 cm slice whose outline covers the most ground.
    zs = np.arange(q[:, 2].min(), q[:, 2].max(), 0.05)
    area = [np.ptp(s[:, 0]) * np.ptp(s[:, 1]) if len(s := q[(q[:, 2] >= z) & (q[:, 2] < z + 0.05)]) > 3 else 0 for z in zs]
    z0 = zs[int(np.argmax(area))]
    rim = q[(q[:, 2] >= z0 - 0.03) & (q[:, 2] < z0 + 0.08)]
    x0, y0 = rim[:, :2].min(0)
    x1, y1 = rim[:, :2].max(0)
    zr = float(rim[:, 2][np.argmax(np.abs(rim[:, 0] - (x0 + x1) / 2) + np.abs(rim[:, 1] - (y0 + y1) / 2))])
    zb = BOTTOM if BOTTOM is not None else (min(low_old) if low_old else q[:, 2].min() - 0.3)
    h = zr - zb
    # Sides anticlockwise seen from above: (start corner, along, outward)
    sides = [((x1, y0), (0, 1), (1, 0)), ((x1, y1), (-1, 0), (0, 1)), ((x0, y1), (0, -1), (-1, 0)), ((x0, y0), (1, 0), (0, -1))]
    P, count = [], 0
    for (sx, sy), along, out in sides:
        length = abs((x1 - x0) if along[0] else (y1 - y0))
        n = min(MOST, max(1, round(length / WIDTH)))
        w = (length - GAP * (n + 1)) / n
        for k in range(n):
            s = GAP + w / 2 + k * (w + GAP)
            hinge = (sx + along[0] * s, sy + along[1] * s, zr)
            P, Nn, U = plate(w, h, T)
            nodes.append({"name": f"flap_{name}", "parent": i,
                          # x along the hinge, chosen so that x, y (outward), z (up) turn the right way round
                          "transform": [out[1], -out[0], 0, out[0], out[1], 0, 0, 0, 1, *hinge],
                          "parts": [{"positions": [round(float(v), 5) for v in np.array(P).ravel()],
                                     "normals": [round(float(v), 4) for v in np.array(Nn).ravel()],
                                     "uvs": [round(float(v), 6) for v in np.array(U).ravel()],
                                     "indices": list(range(len(P))), "maps": dict(MAPS),
                                     **{k2: v for k2, v in look.items()
                                        if k2 not in ("positions", "normals", "uvs", "indices", "maps", "ao")}}]})
            rig["flaps"].append(len(nodes) - 1)
            count += 1
            total += len(P) // 3
    report.append(f"{name}: edge at z {zr:.2f}, {x1 - x0:.2f} x {y1 - y0:.2f} m, {count} flaps {h:.2f} m deep")
json.dump(model, open(dst, "w"), separators=(",", ":"))
print("\n".join(report), f"\n{total} triangles in flaps")
