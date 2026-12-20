"""The black boxes of an original texture sunk a little into the original mesh (user 2026-12-18, Dozer: "nur die großen
schwarzen Kästen so ein bisschen rein"; the grey things in them and the yellow accents stay paint). Everything of the
texture that is not red paint counts as box; small specks are dropped. Each triangle of the part is cut along the boxes'
outlines (in its UV), the box side moved inwards along the smoothed normal, so neighbouring triangles stay closed, and
steep walls are put where box meets paint. The part keeps its texture and UVs.
    blender -b --factory-startup --python-exit-code 1 -P sink_dark.py -- <classic> <id> <node> <part> <texture.png> [depth] [px] [--drop=<node>:<part>] [--boxes=<style/boxes/x.json>]
Works on <classic>/built/models/red/<id>.json; if there is none, starts from <classic>/remake/models/red/<id>.json.
depth in model units (default 0.04), px the smallest box side in texture pixels at 128 (default 3)."""
import json, os, sys
import bpy
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

args = sys.argv[sys.argv.index("--") + 1:]
opts = [a for a in args if a.startswith("--")]
args = [a for a in args if not a.startswith("--")] + opts
classic, model_id, node_name, part_no, texture = args[:5]
part_no = int(part_no)
rest = [a for a in args[5:] if not a.startswith('--')]
depth = float(rest[0]) if rest else 0.04
smallest = int(rest[1]) if len(rest) > 1 else 3
R = 128   # the mask's size: the boxes are big, a coarse outline is enough and stays light

built = os.path.join(classic, "built", "models", "red", model_id + ".json")
source = built if os.path.isfile(built) else os.path.join(classic, "remake", "models", "red", model_id + ".json")
model = json.load(open(source))


def world(i):
    m = np.eye(4)
    while i >= 0:
        node = model["rig"]["nodes"][i]
        t = np.array(node["transform"], float).reshape(4, 3)
        here_ = np.eye(4); here_[:3, :3] = t[:3].T; here_[:3, 3] = t[3]
        m = here_ @ m
        i = node["parent"] if node["parent"] != i else -1
    return m


# ---- the mask: True where the texture is not red paint
img = bpy.data.images.load(os.path.abspath(texture))
w, h = img.size
px = np.array(img.pixels[:]).reshape(h, w, 4)[::-1, :, :3]   # row 0 at the top, as the picture reads
r, g, b = px[..., 0], px[..., 1], px[..., 2]
red = (r > 0.3) & (r > 1.7 * g) & (r > 1.7 * b)
small = red.reshape(R, h // R, R, w // R).mean(axis=(1, 3)) > 0.5
box = ~small


def grow(m, k):   # k > 0 dilates, k < 0 erodes, by one cell per step
    for _ in range(abs(k)):
        p = np.pad(m, 1, constant_values=k < 0)
        n = [p[1:-1, 1:-1], p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]
        m = np.logical_or.reduce(n) if k > 0 else np.logical_and.reduce(n)
    return m


box = grow(grow(box, -(smallest // 2)), smallest // 2)   # thin lines and specks out
box = grow(grow(box, 1), -1)                             # small gaps closed
box = grow(box, 2)   # past the UV islands' edges, so a box ending on one leaves no thin strip of paint standing

# ---- outlines by marching squares, chained and thinned
segs = []
v = np.pad(box, 1).astype(int)
H, W = v.shape
for y in range(H - 1):
    for x in range(W - 1):
        a, b_, c, d = v[y, x], v[y, x + 1], v[y + 1, x + 1], v[y + 1, x]
        k = a * 8 + b_ * 4 + c * 2 + d
        if k in (0, 15):
            continue
        top, right, bottom, left = (x + .5, y), (x + 1, y + .5), (x + .5, y + 1), (x, y + .5)
        table = {1: [(left, bottom)], 2: [(bottom, right)], 3: [(left, right)], 4: [(top, right)],
                 5: [(left, top), (bottom, right)], 6: [(top, bottom)], 7: [(left, top)], 8: [(top, left)],
                 9: [(top, bottom)], 10: [(top, right), (left, bottom)], 11: [(top, right)], 12: [(left, right)],
                 13: [(bottom, right)], 14: [(left, bottom)]}
        segs += table[k]
ends = {}
for s in segs:
    for p in s:
        ends.setdefault(p, []).append(s)
used, lines = set(), []
for s in segs:
    if id(s) in used:
        continue
    used.add(id(s)); line = [s[0], s[1]]
    while True:
        nxt = [t for t in ends[line[-1]] if id(t) not in used]
        if not nxt:
            break
        t = nxt[0]; used.add(id(t))
        line.append(t[1] if t[0] == line[-1] else t[0])
    lines.append(line)


def thin(pts, tol=0.7):
    if len(pts) < 3:
        return pts
    a, b_ = np.array(pts[0]), np.array(pts[-1])
    d = b_ - a
    n = np.linalg.norm(d)
    dist = [abs(d[0] * (p[1] - a[1]) - d[1] * (p[0] - a[0])) / n if n > 1e-9 else np.linalg.norm(np.array(p) - a) for p in pts]
    i = int(np.argmax(dist))
    if dist[i] > tol:
        return thin(pts[:i + 1], tol)[:-1] + thin(pts[i:], tol)
    return [pts[0], pts[-1]]


outline = []   # segments in UV (0..1, v up as the part stores it)
for line in lines:
    pts = thin(line)
    for p, q in zip(pts, pts[1:]):
        outline.append(((p[0] - 1) / R, 1 - (p[1] - 1) / R, (q[0] - 1) / R, 1 - (q[1] - 1) / R))
outline = np.array(outline)


boxes_file = next((a[8:] for a in args if a.startswith("--boxes=")), None)
if boxes_file:   # the boxes set by hand (style/boxes/<texture>.json, pixels of the texture): these, not the colours
    hand = json.load(open(boxes_file))["boxes"]
    for b in hand:   # 3 px wider all round, so a box ending on a UV island's edge leaves no strip of paint standing
        q = np.array(b["poly"], float); c = q.mean(0)
        r = np.linalg.norm(q - c, axis=1, keepdims=True)
        b["poly"] = (c + (q - c) * (r + 3) / np.maximum(r, 1e-6)).tolist()
    tw, th = w, h
    outline = np.array([(p_[0] / tw, 1 - p_[1] / th, q[0] / tw, 1 - q[1] / th)
                        for b in hand for p_, q in zip(b["poly"], b["poly"][1:] + b["poly"][:1])])
    print(f"  {len(hand)} boxes set by hand")


def is_box(u, v_):
    """Inside the outlines (they are closed loops), counted along a ray to +u: the same lines the pieces were cut by,
    so a sliver beside a line lands on its own side, which a pixel of the mask would not always say."""
    x0, y0, x1, y1 = outline.T
    crosses = (y0 > v_) != (y1 > v_)
    at = x0 + (v_ - y0) * (x1 - x0) / np.where(y1 == y0, 1, y1 - y0)
    return bool(np.count_nonzero(crosses & (at > u)) % 2)


# ---- the part
nodes = model["rig"]["nodes"]
ni = next(i for i, n in enumerate(nodes) if n["name"] == node_name)
part = nodes[ni]["parts"][part_no]
P = np.array(part["positions"]).reshape(-1, 3, 3)
N = np.array(part["normals"]).reshape(-1, 3, 3)
U = np.array(part["uvs"]).reshape(-1, 3, 2)
key = lambda p: tuple(np.round(p, 3))   # the original corners differ by up to 1e-3 where they meet
smooth = {}
for tri in P:
    fn = np.cross(tri[1] - tri[0], tri[2] - tri[0])
    for p in tri:
        smooth.setdefault(key(p), np.zeros(3)); smooth[key(p)] += fn
size = np.ptp(P.reshape(-1, 3), axis=0)
print(f"{node_name} part {part_no}: {len(P)} triangles, size {size.round(2)}, {len(outline)} outline segments, depth {depth}")


def clip(seg, tri):
    """The piece of a segment inside a UV triangle (Cyrus-Beck), or None."""
    p0, p1 = np.array(seg[:2]), np.array(seg[2:])
    d = p1 - p0
    t0, t1 = 0.0, 1.0
    c = tri.mean(0)
    for k in range(3):
        a, b_ = tri[k], tri[(k + 1) % 3]
        e = b_ - a
        n = np.array([e[1], -e[0]])
        if n @ (c - a) > 0:
            n = -n                     # n points out of the triangle
        den = n @ d; num = n @ (p0 - a)
        if abs(den) < 1e-12:
            if num > 0:
                return None
            continue
        t = -num / den
        if den > 0:
            t1 = min(t1, t)
        else:
            t0 = max(t0, t)
        if t0 > t1:
            return None
    return p0 + d * t0, p0 + d * t1


def edge_param(uv, k, q):
    """Where a UV point lies along the triangle's edge k (0..1), or None if it is not on it."""
    a, b_ = uv[k], uv[(k + 1) % 3]
    e = b_ - a
    L = e @ e
    if L < 1e-14:
        return None
    t = (q - a) @ e / L
    off = np.linalg.norm(a + e * t - q)
    return t if off < 1e-5 + 1e-4 * np.sqrt(L) and 1e-4 < t < 1 - 1e-4 else None


# pass 1: each triangle's own cuts, and where they meet its edges, shared by 3D edge so both neighbours split alike
cuts, splits = [], {}
for tri, uv_ in zip(P, U):
    uv = uv_ - np.floor(uv_.mean(0))
    lo, hi = uv.min(0), uv.max(0)
    near = outline[(np.minimum(outline[:, 0], outline[:, 2]) <= hi[0]) & (np.maximum(outline[:, 0], outline[:, 2]) >= lo[0])
                   & (np.minimum(outline[:, 1], outline[:, 3]) <= hi[1]) & (np.maximum(outline[:, 1], outline[:, 3]) >= lo[1])]
    mine = []
    for s_ in near:
        c = clip(s_, uv)
        if c is None or np.linalg.norm(c[1] - c[0]) < 1e-6:
            continue
        mine.append(c)
        for q in c:
            for k in range(3):
                t = edge_param(uv, k, q)
                if t is None:
                    continue
                ka, kb = key(tri[k]), key(tri[(k + 1) % 3])
                splits.setdefault(tuple(sorted((ka, kb))), set()).add(round(t if ka < kb else 1 - t, 5))
    cuts.append(mine)
corners_3d = {key(p): p for tri in P for p in tri}
for tri in P:   # the original mesh's T-junctions: a corner of one triangle in the middle of another's edge
    for k in range(3):
        a, b_ = tri[k], tri[(k + 1) % 3]
        e = b_ - a; L = e @ e
        if L < 1e-12:
            continue
        ka, kb = key(a), key(b_)
        for kq, q in corners_3d.items():
            t = (q - a) @ e / L
            if 1e-3 < t < 1 - 1e-3 and np.linalg.norm(a + e * t - q) < 2e-3:
                splits.setdefault(tuple(sorted((ka, kb))), set()).add(round(t if ka < kb else 1 - t, 5))

faces = []   # (corners 3x3, normals 3x3, uvs 3x2, sunk, push directions)
for tri, nrm, uv_, mine in zip(P, N, U, cuts):
    shift = np.floor(uv_.mean(0))   # a wrapped triangle back into 0..1 for the mask, its UVs kept
    uv = uv_ - shift
    area = abs((uv[1, 0] - uv[0, 0]) * (uv[2, 1] - uv[0, 1]) - (uv[1, 1] - uv[0, 1]) * (uv[2, 0] - uv[0, 0]))
    dirs = [smooth[key(p)] / max(np.linalg.norm(smooth[key(p)]), 1e-9) for p in tri]
    if area < 1e-8:
        faces.append((tri, nrm, uv_, False, np.array(dirs))); continue
    # the triangle's own frame (corners at 0,0 / 1,0 / 0,1): Blender triangulates in single precision, and many UV
    # triangles are tiny, so their pieces would slip a little in 3D and open hairline cracks
    C = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    frame = np.linalg.inv(np.array([uv[1] - uv[0], uv[2] - uv[0]]).T)
    local = lambda q: frame @ (np.array(q) - uv[0])
    pts, cons = [tuple(p) for p in C], []
    for k in range(3):   # the edges, split where any triangle on them was cut
        ka, kb = key(tri[k]), key(tri[(k + 1) % 3])
        ts = sorted(t if ka < kb else 1 - t for t in splits.get(tuple(sorted((ka, kb))), ()))
        chain = [k] + [None] * len(ts) + [(k + 1) % 3]
        for j, t in enumerate(ts):
            chain[j + 1] = len(pts); pts.append(tuple(C[k] + (C[(k + 1) % 3] - C[k]) * t))
        cons += list(zip(chain, chain[1:]))
    def snap(q):   # a cut's end on an edge takes the very point the edge was split at
        for k in range(3):
            t = edge_param(C, k, q)
            if t is not None:
                ka, kb = key(tri[k]), key(tri[(k + 1) % 3])
                t = round(t if ka < kb else 1 - t, 5)
                return tuple(C[k] + (C[(k + 1) % 3] - C[k]) * (t if ka < kb else 1 - t))
        return tuple(q)
    for c in mine:
        cons.append((len(pts), len(pts) + 1)); pts += [snap(local(c[0])), snap(local(c[1]))]
    verts, _, cdt_faces, *_ = delaunay_2d_cdt([Vector(p) for p in pts], cons, [], 0, 1e-6)
    vs = np.array([(q.x, q.y) for q in verts], float)
    for f in cdt_faces:
        lf = vs[list(f)]
        bary = np.column_stack([1 - lf[:, 0] - lf[:, 1], lf[:, 0], lf[:, 1]]).clip(0, 1)
        bary /= bary.sum(1, keepdims=True)
        corners, normals, cuv = bary @ tri, bary @ nrm, bary @ uv
        d = bary @ np.array(dirs)   # not normalised: points on an edge stay on the moved edge
        for j, q in enumerate(corners):   # where another triangle has its corner, move as that corner moves
            sm = smooth.get(key(q))
            if sm is not None:
                d[j] = sm / max(np.linalg.norm(sm), 1e-9)
        faces.append((corners, normals, cuv + shift, is_box(*cuv.mean(0)), d))

# ---- T-junctions: a piece's corner in the middle of a neighbour's edge splits that edge, so nothing tears when sunk
def mend(faces):
    allv = np.unique(np.concatenate([np.asarray(f[0]) for f in faces]).round(6), axis=0)
    out_ = []
    for c, n, uv, sunk, d in faces:
        c, n, uv, d = (np.asarray(x, float) for x in (c, n, uv, d))
        ring = []   # corners and the points on each edge, in order around
        for k in range(3):
            a, b_ = c[k], c[(k + 1) % 3]
            e = b_ - a; L = e @ e
            ring.append((k, 0.0))
            if L < 1e-14:
                continue
            t = (allv - a) @ e / L
            off = np.linalg.norm(a + np.outer(t, e) - allv, axis=1)
            for tt in sorted(t[(t > 1e-4) & (t < 1 - 1e-4) & (off < 2e-5 + 1e-4 * np.sqrt(L))]):
                ring.append((k, tt))
        if len(ring) == 3:
            out_.append((c, n, uv, sunk, d)); continue
        lerp = lambda arr, k, t: arr[k] + (arr[(k + 1) % 3] - arr[k]) * t
        pts = [(lerp(c, k, t), lerp(n, k, t), lerp(uv, k, t), lerp(d, k, t)) for k, t in ring]
        cen = (c.mean(0), n.mean(0), uv.mean(0), d.mean(0))   # a fan from the middle keeps every piece fat enough
        for j in range(len(pts)):
            q0, q1 = pts[j], pts[(j + 1) % len(pts)]
            out_.append((np.array([cen[0], q0[0], q1[0]]), np.array([cen[1], q0[1], q1[1]]), np.array([cen[2], q0[2], q1[2]]),
                         sunk, np.array([cen[3], q0[3], q1[3]])))
    return out_


def weld(faces, tol=5e-5):
    """Points closer than tol become one, so that equal points also round alike."""
    cell, reps = {}, []
    def rep(p_):
        c = tuple(np.floor(p_ / (2 * tol)).astype(int))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for r in cell.get((c[0] + dx, c[1] + dy, c[2] + dz), ()):
                        if np.linalg.norm(reps[r] - p_) < tol:
                            return reps[r]
        reps.append(np.array(p_)); cell.setdefault(c, []).append(len(reps) - 1)
        return reps[-1]
    return [(np.array([rep(p_) for p_ in c]), n, uv, sk, d) for c, n, uv, sk, d in faces]


before = len(faces)
faces = weld(mend(weld(faces)))
print(f"  mended T-junctions: {before} -> {len(faces)} pieces")


def tidy(faces, share=0.02):
    """Small islands, box or paint, take the side around them: along UV seams the original paints the two sides of an
    edge differently, which would leave thin steps and ridges."""
    area = np.array([np.linalg.norm(np.cross(f[0][1] - f[0][0], f[0][2] - f[0][0])) / 2 for f in faces])
    by_edge = {}
    for i, f in enumerate(faces):
        for k in range(3):
            by_edge.setdefault(tuple(sorted((tuple(np.round(f[0][k], 5)), tuple(np.round(f[0][(k + 1) % 3], 5))))), []).append(i)
    flags = [f[3] for f in faces]
    for _ in range(3):
        seen, flips = [False] * len(faces), 0
        for i in range(len(faces)):
            if seen[i]:
                continue
            group, stack, around = [], [i], {}
            seen[i] = True
            while stack:
                j = stack.pop(); group.append(j)
                f = faces[j]
                for k in range(3):
                    for o in by_edge[tuple(sorted((tuple(np.round(f[0][k], 5)), tuple(np.round(f[0][(k + 1) % 3], 5)))))]:
                        if flags[o] == flags[j] and not seen[o]:
                            seen[o] = True; stack.append(o)
                        elif flags[o] != flags[j]:
                            around[o] = True
            if around and area[group].sum() < share * area.sum():
                for j in group:
                    flags[j] = not flags[j]
                flips += 1
        if not flips:
            break
    return [(c, n, uv, fl, d) for (c, n, uv, _, d), fl in zip(faces, flags)]


faces = tidy(faces, 0.02 if not boxes_file else 0.004)

# ---- sink, walls
vkey = lambda p: tuple(np.round(p, 5))   # the pieces' own corners: finer than the original's
push = {}   # one way down per point, whichever piece names it first, so pieces and walls meeting there move alike
for c, n, uv, sunk, d in faces:
    for p_, dd in zip(c, np.asarray(d)):
        push.setdefault(vkey(p_), dd)
down = lambda p_: p_ - push[vkey(p_)] * depth
out = []
edges = {}
for fi, (c, n, uv, sunk, d) in enumerate(faces):
    out.append((np.array([down(p_) for p_ in c]) if sunk else c, n, uv))
    for k in range(3):
        a, b_ = k, (k + 1) % 3
        edges.setdefault(tuple(sorted((vkey(c[a]), vkey(c[b_])))), []).append((fi, a, b_, sunk))
walls = 0
for e, sides in edges.items():
    flags = {s_[3] for s_ in sides}
    if len(flags) < 2:
        continue
    fi, a, b_, _ = next(s_ for s_ in sides if s_[3])
    c, n, uv, _, d = faces[fi]
    top = [c[a], c[b_]]; bottom = [down(c[a]), down(c[b_])]
    inward = faces[fi][0].mean(0) - (c[a] + c[b_]) / 2
    for quad in ((top[0], top[1], bottom[1]), (top[0], bottom[1], bottom[0])):
        q = np.array(quad)
        fn = np.cross(q[1] - q[0], q[2] - q[0])
        if np.linalg.norm(fn) < 1e-12:
            continue
        if fn @ inward < 0:
            q = q[::-1]; fn = -fn
        out.append((q, np.tile(fn / np.linalg.norm(fn), (3, 1)), np.array([uv[a], uv[b_], uv[b_]])))
    walls += 1

# keep the original winding: each face turns its front the way its normals point
Pn, Nn, Un = [], [], []
for q, n, uv in out:
    fn = np.cross(q[1] - q[0], q[2] - q[0])
    if np.linalg.norm(fn) < 1e-12:
        continue
    same = (np.cross(P[0][1] - P[0][0], P[0][2] - P[0][0]) @ N[0].mean(0)) >= 0
    if (fn @ n.mean(0) >= 0) != same:
        q, n, uv = q[::-1], n[::-1], uv[::-1]
    Pn.append(q); Nn.append(n); Un.append(uv)
Pn, Nn, Un = np.array(Pn), np.array(Nn), np.array(Un)
sunk_count = sum(1 for f in faces if f[3])
print(f"  {len(P)} -> {len(Pn)} triangles ({sunk_count} sunk, {walls} wall edges)")
flat = lambda a: np.round(a, 6).ravel().tolist()
ao = float(np.mean(part.get("ao", [1.0])))
part.update(positions=flat(Pn), normals=flat(Nn), uvs=flat(Un), indices=list(range(len(Pn) * 3)), ao=[round(ao, 3)] * (len(Pn) * 3))
for drop in [a[7:] for a in args if a.startswith("--drop=")]:   # node:part, e.g. a decal on its own plane
    name, k = drop.split(":")
    nodes[next(i for i, n in enumerate(nodes) if n["name"] == name)]["parts"].pop(int(k))
    print("  dropped", drop)
flats = []   # the rest pose as the built exports hold it: one entry per node part, in node order
for i, node in enumerate(nodes):
    m = world(i)
    for q in node["parts"]:
        pos = np.array(q["positions"]).reshape(-1, 3); nor = np.array(q["normals"]).reshape(-1, 3)
        e = dict(q); e.update(positions=flat(pos @ m[:3, :3].T + m[:3, 3]), normals=flat(nor @ m[:3, :3].T))
        flats.append(e)
model["parts"] = flats
os.makedirs(os.path.dirname(built), exist_ok=True)
json.dump(model, open(built, "w"), separators=(",", ":"))
print("written", built, sum(len(p["indices"]) // 3 for p in model["parts"]), "triangles")
