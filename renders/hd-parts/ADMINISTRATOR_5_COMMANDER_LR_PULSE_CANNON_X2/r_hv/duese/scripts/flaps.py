"""The Commander's hover pods get the original's flat flaps back, as real plates, in place of Meshy's solid wedges.
For each pod node: Meshy's part is clipped at <zcut> (its wedges below the box go) and loses the blade it had stuck on
the back (triangles beyond x < <xback> or in its plane behind the box; its smear on the back panel is painted over
by fix_back.py); the box is closed below by a flat cap; then every flap of the original
(the flap_b triangles, joined where they share an edge: two in front, two outside, the slanted one at the back) is
built as a plate 4.5 cm thick with bevelled edges, painted with the crisp texture of textures.py in the original's UV
layout. The original's emblem plate becomes a bolted plaque with the spiral (plaque()).
The model's rest-pose parts are rebuilt.
    blender -b --python-exit-code 1 -P flaps.py -- <model.json in> <model.json out> <remake model.json> [zcut -2.13] [xback -1.17]"""
import json, sys
import bpy, bmesh
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
src, dst, remake_path = a[0], a[1], a[2]
ZC = float(a[3]) if len(a) > 3 else -2.13
XB = float(a[4]) if len(a) > 4 else -1.17
T, BEVEL = 0.045, 0.012
MAPS = {k: f"meshy/textures/administrator-5-commander-hv-flaps/{v}" for k, v in
        (("albedo", "albedo.png"), ("orm", "orm.png"), ("normal", "normal.png"))}
CAP_UV = (0.5, 0.03)  # the dark hinge band
EMBLEM, SHRINK = "ksymb_b", 0.75  # the original's emblem plate (and the decal once laid in its place)
EMBLEM_MAPS = {k: f"meshy/textures/administrator-5-commander-hv-emblem/{k}.png" for k in ("albedo", "orm", "normal")}
BLADE = np.array([0.58, 0.81, -0.1]) / np.linalg.norm([0.58, 0.81, -0.1])  # the plane of Meshy's back blade
# Meshy's colour map without the blade's smear on the back panel (fix_back.py)
ALBEDO = "meshy/textures/administrator-5-commander-r_hv-klappen/albedo.png"

model = json.load(open(src))
nodes = model["rig"]["nodes"]
remake = json.load(open(remake_path))
rnodes = remake["rig"]["nodes"]


def tri_normal(p):
    n = np.cross(p[1] - p[0], p[2] - p[0])
    return n / (np.linalg.norm(n) + 1e-12)


def clip(part):
    """Meshy's triangles above ZC (cut where they cross it) and not on the back blade; the cut points."""
    q = np.array(part["positions"]).reshape(-1, 3)
    nn = np.array(part["normals"]).reshape(-1, 3)
    uv = np.array(part["uvs"]).reshape(-1, 2)
    idx = np.array(part.get("indices") or range(len(q))).reshape(-1, 3)
    P, N, U, cut = [], [], [], []
    dropped = 0
    for t in idx:
        p, n, w = q[t], nn[t], uv[t]
        if p.mean(0)[0] < XB or p[:, 0].min() < XB - 0.08 or (p.mean(0)[0] < -0.9 and abs(tri_normal(p) @ BLADE_NODE) > 0.85):
            dropped += 1
            continue
        up = p[:, 2] >= ZC
        if up.all():
            P += list(p); N += list(n); U += list(w)
            continue
        if not up.any():
            dropped += 1
            continue
        poly = []
        for k in range(3):
            j = (k + 1) % 3
            if up[k]:
                poly.append((p[k], n[k], w[k]))
            if up[k] != up[j]:
                s = (ZC - p[k][2]) / (p[j][2] - p[k][2])
                c = (p[k] + s * (p[j] - p[k]), n[k] + s * (n[j] - n[k]), w[k] + s * (w[j] - w[k]))
                poly.append(c)
                cut.append(c[0])
        for k in range(1, len(poly) - 1):
            for c in (poly[0], poly[k], poly[k + 1]):
                P.append(c[0]); N.append(c[1] / (np.linalg.norm(c[1]) + 1e-12)); U.append(c[2])
    part["positions"] = [round(float(v), 5) for v in np.array(P).ravel()]
    part["normals"] = [round(float(v), 4) for v in np.array(N).ravel()]
    part["uvs"] = [round(float(v), 6) for v in np.array(U).ravel()]
    part["indices"] = list(range(len(P)))
    return np.array(cut), dropped, len(P) // 3


def hull2d(pts):
    pts = sorted(set(map(tuple, np.round(pts, 5))))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def flaps_of(rnode):
    """The original's flaps: flap_b triangles that carry the picture, joined by shared edges, as outlines with UVs."""
    part = next(p for p in rnode["parts"] if "flap_b" in p.get("texture", ""))
    q = np.array(part["positions"]).reshape(-1, 3)
    uv = np.array(part["uvs"]).reshape(-1, 2)
    idx = np.array(part.get("indices") or range(len(q))).reshape(-1, 3)
    key = lambda v: tuple(np.round(v, 3))
    tris = []
    for t in idx:
        w = uv[t]
        area = abs((w[1][0] - w[0][0]) * (w[2][1] - w[0][1]) - (w[2][0] - w[0][0]) * (w[1][1] - w[0][1]))
        if area < 0.05 or q[t].mean(0)[2] > -0.2:
            continue
        tris.append([(key(q[k]), q[k], uv[k]) for k in t])
    groups = []
    for tr in tris:
        ks = {v[0] for v in tr}
        hit = [g for g in groups if any(len(ks & {v[0] for v in o}) >= 2 for o in g)]
        merged = [tr] + [o for g in hit for o in g]
        groups = [g for g in groups if all(g is not h for h in hit)] + [merged]
    out = []
    for g in groups:
        edges = {}
        pos, uvs = {}, {}
        for tr in g:
            for k in range(3):
                pos[tr[k][0]], uvs[tr[k][0]] = tr[k][1], tr[k][2]
                e = frozenset((tr[k][0], tr[(k + 1) % 3][0]))
                edges[e] = edges.get(e, 0) + 1
        border = [tuple(e) for e, c in edges.items() if c == 1]
        loop = [border[0][0], border[0][1]]
        while len(loop) < len(border):
            nxt = next(b for e in border for b in e if loop[-1] in e and b != loop[-1] and b != loop[-2])
            loop.append(nxt)
        out.append(([pos[k] for k in loop], [uvs[k] for k in loop]))
    return out


def plate(outline, uvs, centre, thickness=T):
    """A flap as a bevelled plate: triangles (positions, normals, uvs), outward from the pod's centre."""
    pts = [Vector(p) for p in outline]
    mid = sum(pts, Vector()) / len(pts)
    n = sum(((pts[k] - mid).cross(pts[(k + 1) % len(pts)] - mid) for k in range(len(pts))), Vector()).normalized()
    if n.dot(mid - Vector(centre)) < 0:  # turn the loop so it runs anticlockwise about the outward normal
        pts, uvs, n = pts[::-1], uvs[::-1], -n
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new()
    vs = [bm.verts.new(p) for p in pts]
    face = bm.faces.new(vs)
    for loop, w in zip(face.loops, uvs):
        loop[layer].uv = (float(w[0]), float(w[1]))
    ext = bmesh.ops.extrude_face_region(bm, geom=[face])
    moved = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=-n * thickness, verts=moved)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.normal_update()
    rims = [e for e in bm.edges if len(e.link_faces) == 2 and abs(e.link_faces[0].normal.dot(e.link_faces[1].normal)) < 0.7]
    bmesh.ops.bevel(bm, geom=rims, offset=BEVEL, segments=1, affect="EDGES", clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    P, N, U = [], [], []
    for f in bm.faces:
        fn = f.normal
        for loop in f.loops:
            P.append(tuple(loop.vert.co)); N.append(tuple(fn)); U.append(tuple(loop[layer].uv))
    bm.free()
    return P, N, U


def plaque(rnode, hull, centre):
    """The Commander's spiral as a bolted plate: a square on the original emblem plate's middle, 75 % of its width, set on the outermost
    panel under it (4 cm proud: Meshy's panel edges reach out between its corners) and deep enough to reach the deepest panel behind it, so no gap shows."""
    part = next(p for p in rnode["parts"] if EMBLEM in p.get("texture", ""))
    q = np.array(part["positions"]).reshape(-1, 3)
    uv = np.array(part["uvs"]).reshape(-1, 2)
    corners = {}
    for k in range(len(q)):
        corners.setdefault(tuple(np.round(uv[k], 3)), (q[k], uv[k]))
    quad = sorted(corners.values(), key=lambda c: np.arctan2(c[1][1] - 0.5, c[1][0] - 0.5))
    pts = np.array([c[0] for c in quad])
    cen = pts.mean(0)
    n = tri_normal(pts[:3])
    if n @ (cen - centre) < 0:
        n = -n
    e1 = (pts[1] - pts[0]) / np.linalg.norm(pts[1] - pts[0])
    e2 = np.cross(n, e1)
    side = SHRINK * min(np.ptp((pts - cen) @ e1), np.ptp((pts - cen) @ e2))  # square, so the spiral stays round
    pts = np.array([cen + side / 2 * (np.sign((p - cen) @ e1) * e1 + np.sign((p - cen) @ e2) * e2) for p in pts])
    flat = np.c_[(pts - cen) @ e1, (pts - cen) @ e2]
    rel = hull - cen
    depth = rel @ n
    xy = np.c_[rel @ e1, rel @ e2]
    inside = np.ones(len(hull), bool)
    sign = np.sign(np.cross(flat[1] - flat[0], flat[2] - flat[1]))
    for k in range(4):
        a_, b_ = flat[k], flat[(k + 1) % 4]
        inside &= sign * ((b_[0] - a_[0]) * (xy[:, 1] - a_[1]) - (b_[1] - a_[1]) * (xy[:, 0] - a_[0])) >= 0
    inside &= depth > -0.6
    front, back = depth[inside].max() + 0.04, depth[inside].min() - 0.02
    thick = float(np.clip(front - back, 0.04, 0.35))
    return plate([tuple(p + n * front) for p in pts], [c[1] for c in quad], centre, thick), front, thick


report = []
for name in ("r_hv", "l_hv"):
    i = next(k for k, nd in enumerate(nodes) if nd["name"] == name)
    ri = next(k for k, nd in enumerate(rnodes) if nd["name"] == name)
    node = nodes[i]
    node["parts"] = [p for p in node["parts"] if not (p.get("maps") and ("hv-flaps" in p["maps"]["albedo"] or "hv-emblem" in p["maps"]["albedo"]))
                     and EMBLEM not in p.get("texture", "")]
    meshy = next(p for p in node["parts"] if p.get("maps"))
    before = len(meshy["indices"]) // 3
    meshy["maps"] = dict(meshy["maps"], albedo=ALBEDO)
    side = np.sign(np.array(meshy["positions"]).reshape(-1, 3)[:, 1].mean())  # the left pod is the right one mirrored in y
    BLADE_NODE = BLADE * np.array([1, side, 1])
    cut, dropped, kept = clip(meshy)
    box = np.array(meshy["positions"]).reshape(-1, 3)
    centre = box.mean(0)
    P, N, U = [], [], []
    ring = hull2d(cut[:, :2])
    for k in range(1, len(ring) - 1):  # the cap: the hull runs anticlockwise seen from above, so reversed it faces down
        for c in (ring[0], ring[k + 1], ring[k]):
            P.append((c[0], c[1], ZC)); N.append((0, 0, -1)); U.append(CAP_UV)
    flaps = flaps_of(rnodes[ri])
    # Meshy's box is narrower towards the machine's middle than the original's (inner wall at |y| 0.76, not 0.66 to
    # 0.69), so the inner front flap stood over it (user 2026-12-08): no flap reaches further in than the wall.
    low = box[box[:, 2] < ZC + 0.25]
    wall = np.abs(low[:, 1]).min() + 0.01
    for outline, _ in flaps:
        for p in outline:
            if abs(p[1]) < wall:
                p[1] = np.sign(p[1]) * wall
    for outline, uvs in flaps:
        p, nn, w = plate(outline, uvs, centre)
        P += p; N += nn; U += w
    part = {k: v for k, v in meshy.items() if k not in ("positions", "normals", "uvs", "indices", "maps")}
    part["positions"] = [round(float(v), 5) for v in np.array(P).ravel()]
    part["normals"] = [round(float(v), 4) for v in np.array(N).ravel()]
    part["uvs"] = [round(float(v), 6) for v in np.array(U).ravel()]
    part["indices"] = list(range(len(P)))
    part["maps"] = dict(MAPS)
    node["parts"].append(part)
    hull = np.array(meshy["positions"]).reshape(-1, 3)
    hull = np.r_[hull, hull.reshape(-1, 3, 3).mean(1)]
    (p, nn, w), front, thick = plaque(rnodes[ri], hull, centre)
    badge = dict(part)
    badge["positions"] = [round(float(v), 5) for v in np.array(p).ravel()]
    badge["normals"] = [round(float(v), 4) for v in np.array(nn).ravel()]
    badge["uvs"] = [round(float(v), 6) for v in np.array(w).ravel()]
    badge["indices"] = list(range(len(p)))
    badge["maps"] = dict(EMBLEM_MAPS)
    node["parts"].append(badge)
    report.append(f"{name}: Meshy {before} -> {kept} triangles ({dropped} dropped), cap {len(ring) - 2}, "
                  f"{len(flaps)} flaps, new part {len(P) // 3} triangles; plaque {len(p) // 3} triangles, "
                  f"{front:.3f} m out, {thick:.3f} m deep")


def matrix(v):
    m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = v[0:3], v[3:6], v[6:9], v[9:12]
    return m


world = {}


def of(k):
    if k not in world:
        p = nodes[k]["parent"]
        world[k] = (of(p) @ matrix(nodes[k]["transform"])) if 0 <= p < len(nodes) and p != k else matrix(nodes[k]["transform"])
    return world[k]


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
model["parts"] = rest
json.dump(model, open(dst, "w"), separators=(",", ":"))
print("\n".join(report))
