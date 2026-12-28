# Meshy's hull made ready for the rig: hood built from its one clean quarter, one half of the face turned red (yellow and
# red change places there), cut into hip / body / head, laid onto the original's box, solid antenna blades on the
# original's lines.
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
W = "C:/Projekte/machines/renders/hd-parts/commander4/"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=W + "vorlage.glb"); old = [o for o in bpy.data.objects if o.type == "MESH"]
P = np.array([o.matrix_world @ v.co for o in old for v in o.data.vertices]); lo, hi = P.min(0), P.max(0)
hip = [o for o in old if o.name.startswith("hip")][0]; zh = max((hip.matrix_world @ v.co).z for v in hip.data.vertices)
for o in old: bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=W + "t25/rumpf/model.glb"); o = [o for o in bpy.data.objects if o.type == "MESH"][0]
me = o.data; me.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix(); mat = me.materials[0]
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
uvl = bm.loops.layers.uv.active; bm.faces.ensure_lookup_table()
seen = set(); comps = []
for f in bm.faces:
    if f in seen: continue
    st = [f]; seen.add(f); c = []
    while st:
        q = st.pop(); c.append(q)
        for v in q.verts:
            for n in v.link_faces:
                if n not in seen: seen.add(n); st.append(n)
    comps.append(c)
comps.sort(key=len, reverse=True); main = comps[0]; print("RESULT comps", [len(c) for c in comps])

# --- the red half
p = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
node = p.inputs["Base Color"].links[0].from_node; im = node.image; N = im.size[0]
a = np.array(im.pixels[:], np.float32).reshape(N, N, 4); pos = np.full((N, N, 3), np.nan, np.float32)
for f in main:
    t = np.array([l[uvl].uv for l in f.loops]) * N; V = np.array([v.co for v in f.verts]); A, B, C = t[:3]
    D = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0])
    if abs(D) < 1e-9: continue
    x0, y0 = np.floor(t.min(0) - 2).astype(int); x1, y1 = np.ceil(t.max(0) + 2).astype(int)
    X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); px, py = X + .5, Y + .5
    u = ((px - A[0]) * (C[1] - A[1]) - (py - A[1]) * (C[0] - A[0])) / D
    v = ((B[0] - A[0]) * (py - A[1]) - (B[1] - A[1]) * (px - A[0])) / D
    pad = 2 / max(1, np.sqrt(abs(D))); m = (u > -pad) & (v > -pad) & (u + v < 1 + pad); inside = (u >= 0) & (v >= 0) & (u + v <= 1)
    Q = V[0] + u[..., None] * (V[1] - V[0]) + v[..., None] * (V[2] - V[0]); ys, xs = Y[m] % N, X[m] % N
    free = np.isnan(pos[ys, xs, 0]) | inside[m]; pos[ys[free], xs[free]] = Q[m][free]
x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]; ax_ = np.abs(x)
zone = (z > -.196) & (z < .099) & ~((z > .035) & (ax_ < .135)) & ~((z < -.066) & (ax_ < .025 + (-.066 - z) * .35))
c = a[..., :3]; mx, mn = c.max(2), c.min(2); d = mx - mn + 1e-9; sat = d / (mx + 1e-9); r, g, b = c[..., 0], c[..., 1], c[..., 2]
h = np.where(mx == r, (g - b) / d, np.where(mx == g, 2 + (b - r) / d, 4 + (r - g) / d)) * 60; h = (h + 180) % 360 - 180
w = np.clip((sat - .25) / .2, 0, 1) * np.clip((mx - .12) / .15, 0, 1) * ((h > -25) & (h < 62)) * zone
own = np.clip((h - 10) / 22, 0, 1)
# how yellow the good quarter (front, x < 0) is at each place, in a small grid; the other quarters follow it
G = .004; dim = (96, 56, 84); cell = lambda m: (np.abs(x[m]) / G, np.abs(y[m]) / G, (z[m] + .2) / G)
src = (w > .5) & (x < -.002) & (y < 0); I = tuple(np.clip(q.astype(int), 0, n - 1) for q, n in zip(cell(src), dim))
num, den = np.zeros(dim), np.zeros(dim); np.add.at(num, I, own[src]); np.add.at(den, I, 1.); num /= np.maximum(den, 1); den = (den > 0) * 1.; num *= den
def soft(q, n):
    for _ in range(n):
        for k_ in range(3): q = (np.roll(q, 1, k_) + 2 * q + np.roll(q, -1, k_)) / 4
    return q
n0, d0 = soft(num, 3), soft(den, 3); n1, d1 = soft(num, 40), soft(den, 40); Yg = np.where(d0 > .02, n0 / np.maximum(d0, 1e-6), np.where(d1 > 1e-5, n1 / np.maximum(d1, 1e-9), 1.))
do = (w > 0) & ~((x < 0) & (y < 0)); C_ = [np.clip(q - .5, 0, n - 1.001) for q, n in zip(cell(do), dim)]; yt = np.zeros(do.sum())
for cx in (0, 1):
    for cy in (0, 1):
        for cz in (0, 1):
            wt = 1.; J = []
            for q, s_ in zip(C_, (cx, cy, cz)): fl = np.floor(q); wt = wt * ((q - fl) if s_ else (1 - q + fl)); J.append(fl.astype(int) + s_)
            yt += wt * Yg[tuple(J)]
yt = np.clip((yt - .4) / .2, 0, 1); yt = np.where(x[do] > 0, 1 - yt, yt); want = own.copy(); want[do] = yt
w = w * np.abs(want - own); h2 = np.clip(40 - h, 1, 39)
v2 = np.where(own > .5, mx * .93, np.minimum(1, mx * 1.12)); s2 = np.clip(sat * (1 + .12 * own), 0, .92); k = lambda n: (n + h2 / 60) % 6
hsv = np.stack([v2 * (1 - s2 * np.clip(np.minimum(k(n), 4 - k(n)), 0, 1)) for n in (5, 3, 1)], 2)
a[..., :3] = c * (1 - w[..., None]) + hsv * w[..., None]; print("RESULT recoloured", (w > .5).mean().round(4))
new = bpy.data.images.new("albedo", N, N); new.pixels.foreach_set(a.ravel()); new.filepath_raw = W + "rumpf-albedo.png"
new.file_format = "PNG"; new.save(); node.image = new


# --- plain patches of paint for the antennas: the evenest big faces
def patch(want):
    best = None
    for f in main:
        t = np.array([l[uvl].uv for l in f.loops]) * N; e1, e2 = t[1] - t[0], t[2] - t[0]; ar = abs(e1[0] * e2[1] - e1[1] * e2[0]) / 2
        if ar < 1500: continue
        at = np.random.default_rng(1).dirichlet((2, 2, 2), 80) @ t[:3]
        s = np.array([a[int(q[1]) % N, int(q[0]) % N, :3] for q in at]); e = np.abs(s - want).mean()
        if best is None or e < best[0]: best = (e, t / N, ar)
    print("RESULT patch", round(float(best[0]), 3), round(best[2])); return best[1]


yel, redp = patch(np.array([.95, .65, .22])), patch(np.array([.88, .13, .1]))


# --- pieces
def piece(faces):
    n = bm.copy(); n.faces.ensure_lookup_table(); idx = {f.index for f in faces}
    bmesh.ops.delete(n, geom=[f for f in n.faces if f.index not in idx], context="FACES"); return n


everything = lambda q: q.verts[:] + q.edges[:] + q.faces[:]
bm.faces.index_update(); H = piece(comps[1]); L = piece(main)
for no in ((1, 0, 0), (0, 1, 0)):
    bmesh.ops.bisect_plane(H, geom=everything(H), plane_co=(0, 0, 0), plane_no=no, clear_outer=True, dist=1e-5)
for ax in (0, 1):
    S = [1, 1, 1]; S[ax] = -1; g_ = bmesh.ops.duplicate(H, geom=everything(H))["geom"]
    bmesh.ops.transform(H, matrix=Matrix.Diagonal(S + [1]), space=Matrix(), verts=[v for v in g_ if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.reverse_faces(H, faces=[f for f in g_ if isinstance(f, bmesh.types.BMFace)])
bmesh.ops.remove_doubles(H, verts=H.verts, dist=2e-4)
# where the hood is open, a dark core shows instead of its inside; the side recess gets five clean louvres
hl = H.loops.layers.uv.active
def spot(want):  # an even patch of the picture used by the hood: a dark one for the core, steel for the louvres
    best = None
    for f in H.faces:
        q = np.array([l[hl].uv for l in f.loops])[:3]; s = np.array([a[int(u[1] * N) % N, int(u[0] * N) % N, :3] for u in np.random.default_rng(2).dirichlet((3, 3, 3), 40) @ q])
        e = np.abs(s - want).mean() + s.std(0).mean()
        if best is None or e < best[0]: best = (e, q.mean(0))
    print("RESULT spot", round(float(best[0]), 3)); return best[1]
dark, steel = spot(np.array([.06, .06, .07])), spot(np.array([.36, .36, .37]))
def add(tris, u):
    for tr in tris:
        F = H.faces.new([H.verts.new(q) for q in tr]); F.normal_update()
        for l in F.loops: l[hl].uv = u
old_ = [f for f in H.faces if all(abs(v.co.y) < .0455 and .195 < v.co.z < .335 and abs(v.co.x) > .1 for v in f.verts)]
print("RESULT old louvre faces", len(old_)); bmesh.ops.delete(H, geom=old_, context="FACES")
hull = bmesh.new()
for v in H.verts: hull.verts.new(v.co)
g_ = bmesh.ops.convex_hull(hull, input=hull.verts)["geom"]; bmesh.ops.delete(hull, geom=[v for v in hull.verts if not v.link_faces], context="VERTS")
bmesh.ops.dissolve_limit(hull, angle_limit=.12, verts=hull.verts, edges=hull.edges); bmesh.ops.triangulate(hull, faces=hull.faces)
hc = Vector((0, 0, .27)); core = [[hc + Vector(((v.co.x - 0) * .9, v.co.y * .9, (v.co.z - .27) * .94)) for v in f.verts] for f in hull.faces]
print("RESULT core", len(core)); add(core, dark)
wall = lambda z_: .121 + (z_ - .097) * .285  # the hood's side plane
for s_ in (1, -1):
    for i_ in range(5):
        z0 = .212 + i_ * .0235; hw = .042 - i_ * .0048; out = wall(z0)
        A_, B_, C2 = (s_ * (out - .042), z0 + .019), (s_ * (out - .02), z0 + .002), (s_ * (out - .042), z0 - .004)
        E = [[Vector((q[0], yy, q[1])) for q in (A_, B_, C2)] for yy in (-hw, hw)]
        T3 = [E[0], E[1][::-1]] + [t_ for j in range(3) for t_ in ([E[0][j], E[1][j], E[1][(j + 1) % 3]], [E[0][j], E[1][(j + 1) % 3], E[0][(j + 1) % 3]])]
        mid = sum((q for r_ in E for q in r_), Vector()) / 6
        add([q if (q[1] - q[0]).cross(q[2] - q[0]).dot((q[0] + q[1] + q[2]) / 3 - mid) > 0 else q[::-1] for q in T3], steel)
allv = np.array([[-v.co.y, v.co.x, v.co.z] for q in (H, L) for v in q.verts]); l2, h2_ = allv.min(0), allv.max(0)
T = (Matrix.Translation(lo) @ Matrix.Diagonal(list((hi - lo) / (h2_ - l2)) + [1]) @ Matrix.Translation(-Vector(l2))
     @ Matrix(((0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
print("RESULT stretch", ((hi - lo) / (h2_ - l2)).round(3))
for q in (H, L): q.transform(T)
# the wedge apart from the neck, just above its top, closed there
cut = zh + .02; U = L.copy()


def part(q, no):
    e = bmesh.ops.bisect_plane(q, geom=everything(q), plane_co=(0, 0, cut), plane_no=no, clear_outer=True, dist=1e-5)["geom_cut"]
    ed = [x for x in e if isinstance(x, bmesh.types.BMEdge) and x.is_boundary]; lay = q.loops.layers.uv.active
    fs = [f for f in bmesh.ops.triangle_fill(q, edges=ed, use_beauty=True, normal=no)["geom"] if isinstance(f, bmesh.types.BMFace)]
    for f in fs:
        for l in f.loops:
            o_ = [n for n in l.vert.link_loops if n.face not in fs]
            if o_: l[lay].uv = o_[0][lay].uv
    print("RESULT cap", len(ed), len(fs))


part(L, (0, 0, -1)); part(U, (0, 0, 1))
# antenna blades: the original's flat triangles get a ridge on both faces
bl = L.loops.layers.uv.active
bpy.ops.import_scene.gltf(filepath=W + "auf11.glb"); ob = [q for q in bpy.data.objects if q.name.startswith("body")][0]
for f in ob.data.polygons:
    V = [ob.matrix_world @ ob.data.vertices[i].co for i in f.vertices]
    if max(v.z for v in V) < 5: continue
    base, mid, tip = sorted(V, key=lambda v: v.z); n = (mid - base).cross(tip - base).normalized()
    top0 = base.lerp(tip, .34).lerp(mid, .45); uv = yel if base.y < 0 else redp; ce = uv.mean(0); uv = ce + (uv - ce) * .7
    ring = [(base, uv[0]), (mid, uv[1]), (tip, uv[2])]
    for s in (1, -1):
        for i in range(3):
            tri = [ring[i], ring[(i + 1) % 3], (top0 + n * .05 * s, ce)]
            if s < 0: tri = tri[::-1]
            F = L.faces.new([L.verts.new(q[0]) for q in tri]); F.material_index = 0
            for lp, q in zip(F.loops, tri): lp[bl].uv = q[1]
            F.normal_update()
    print("RESULT antenna", [tuple(round(k_, 2) for k_ in v) for v in (base, mid, tip)])
for q in list(bpy.data.objects): bpy.data.objects.remove(q)
for name, q in (("head", H), ("body", L), ("hip", U)):
    bmesh.ops.triangulate(q, faces=q.faces); m = bpy.data.meshes.new(name); q.to_mesh(m); m.materials.clear(); m.materials.append(mat)
    ob = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(ob); m.shade_smooth(); m.set_sharp_from_angle(angle=.6)
    V = np.array([v.co for v in m.vertices]); print("RESULT", name, len(m.polygons), V.min(0).round(2), V.max(0).round(2))
bpy.ops.export_scene.gltf(filepath=W + "teile.glb", export_apply=True)
