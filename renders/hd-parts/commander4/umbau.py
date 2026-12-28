# edits teile.py: flame pattern carried from the good front quarter; loose lamellae out, closed core and clean louvres in
f="C:/Projekte/machines/renders/hd-parts/commander4/teile.py"; t=open(f,encoding="utf-8").read()
a=t.index("x, z = pos[..., 0], pos[..., 2]"); b=t.index("c = a[..., :3]; mx, mn")
t=t[:a]+'''x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]; ax_ = np.abs(x)
zone = (z > -.196) & (z < .099) & ~((z > .035) & (ax_ < .135)) & ~((z < -.066) & (ax_ < .058))
'''+t[b:]
a=t.index("h2 = np.clip(40 - h"); b=t.index("new = bpy.data.images.new(\"albedo\"")
t=t[:a]+'''own = np.clip((h - 10) / 22, 0, 1)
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
'''+t[b:]
t=t.replace("H = piece([f for q in comps[1:] for f in q])","H = piece(comps[1])")
m="allv = np.array([[-v.co.y"
t=t.replace(m,'''# where the hood is open, a dark core shows instead of its inside; the side recess gets five clean louvres
hl = H.loops.layers.uv.active
def spot(want):  # an even patch of the picture used by the hood: a dark one for the core, steel for the louvres
    best = None
    for f in H.faces:
        q = np.array([l[hl].uv for l in f.loops])[:3]; s = np.array([a[int(u[1] * N) % N, int(u[0] * N) % N, :3] for u in np.random.default_rng(2).dirichlet((3, 3, 3), 40) @ q])
        e = np.abs(s - want).mean() + s.std(0).mean()
        if best is None or e < best[0]: best = (e, q.mean(0))
    print("RESULT spot", round(float(best[0]), 3)); return best[1]
dark, steel = spot(np.array([.06, .06, .07])), spot(np.array([.55, .55, .56]))
def add(tris, u):
    for tr in tris:
        F = H.faces.new([H.verts.new(q) for q in tr]); F.normal_update()
        for l in F.loops: l[hl].uv = u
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
        A_, B_, C2 = (s_ * (out - .03), z0 + .019), (s_ * (out + .004), z0 + .002), (s_ * (out - .03), z0 - .004)
        E = [[Vector((q[0], yy, q[1])) for q in (A_, B_, C2)] for yy in (-hw, hw)]
        T3 = [E[0], E[1][::-1]] + [t_ for j in range(3) for t_ in ([E[0][j], E[1][j], E[1][(j + 1) % 3]], [E[0][j], E[1][(j + 1) % 3], E[0][(j + 1) % 3]])]
        mid = sum((q for r_ in E for q in r_), Vector()) / 6
        add([q if (q[1] - q[0]).cross(q[2] - q[0]).dot((q[0] + q[1] + q[2]) / 3 - mid) > 0 else q[::-1] for q in T3], steel)
'''+m,1)
open(f,"w",encoding="utf-8").write(t)
