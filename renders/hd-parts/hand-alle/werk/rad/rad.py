"""The HD wheel for every wheeled machine (original whl_bt.bmp: radius .604, half width .447, axle y, outside +y), modelled by hand.
Low mesh: a round 24-sided carcass, a deep dished rim with a hub and six spokes, and 24 chevron lugs as real geometry.
High mesh: the same shapes with bevels, split lugs, sidewall rings and ribs, slots and bolts; normals, occlusion, edges and part
masks are baked from it and the paint is made from those. Tread and lugs share one quarter of the texture, four times round.
blender -b --factory-startup --python-exit-code 1 -P rad.py -- [size]     writes rad.npz, rad.glb and renders/hd-parts/hand-alle/stufe/wheel-hd/"""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; size = int(A[0]) if A else 2048
R = "C:/Projekte/machines/"; W = R + "renders/hd-parts/rad/"; T = R + "renders/hd-parts/hand-alle/stufe/wheel-hd/"; os.makedirs(T, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
S = 24; TAU = 2 * math.pi
pol = lambda r, a, y: Vector((r * math.cos(a), y, r * math.sin(a)))
# profile points (r, y)
TR, TY = .552, .355                          # carcass under the lugs
SHO, BUL, BEAD = (.500, .425), (.430, .447), (.352, .432)
LIP = (.318, .438); WELL = (.292, .325); HUBR, HUBY = .125, .405; DISCY = .325
# lugs: eight corners from (t along the width 0..1, s across -1..1, height 0/1)
PITCH = TAU / 12; SKEW = math.radians(13)


def lug(k, side):
    a0 = k * PITCH + (PITCH / 2 if side < 0 else 0)
    def f(t, s, h):
        y = .018 + t * (.40 - .018); base = TR - .004; top = .604 - .012 * t ** 2
        if t > .999: y = .432 if h < .5 else .405; base = .492
        half = math.radians(8.3 - 1.3 * h + 1.2 * t); a = a0 + SKEW * (t - .5) + s * half
        r = base + (top - base) * h
        return pol(r, a, side * y)
    def g(t, s, h):  # linear between the corners, so that high and low lie together
        c = lambda i, j, l: f(float(i), 1. if j else -1., float(l)); u = (s + 1) / 2; o = Vector((0, 0, 0))
        for i in (0, 1):
            for j in (0, 1):
                for l in (0, 1): o += c(i, j, l) * ((t if i else 1 - t) * (u if j else 1 - u) * (h if l else 1 - h))
        return o
    return g


def new(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces) if name.startswith("h") else None
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


# ---------------------------------------------------------------- low
low = bmesh.new(); uvl = low.loops.layers.uv.new("uv"); tag = low.faces.layers.int.new("grp")   # grp 1: quarter, repeated
hard = set()


def face(vs, uvs, grp=0, out=None):
    """a face of its own vertices (merged later by group), wound so that it looks along out"""
    n = (vs[1] - vs[0]).cross(vs[2] - vs[0])
    if out is not None and n.dot(out) < 0: vs, uvs = vs[::-1], uvs[::-1]
    f = low.faces.new([low.verts.new(v) for v in vs]); f[tag] = grp
    for l, u in zip(f.loops, uvs): l[uvl].uv = u
    f.smooth = True; return f


ang = [TAU * k / S for k in range(S + 1)]
def disc_uv(c, rad): return lambda q, a: (c[0] + rad * q * math.cos(a), c[1] + rad * q * math.sin(a))
islands = []                                  # vertices are merged inside each of these face groups only
def group(): islands.append([]); return islands[-1]
# side of the tyre with the lip: an annulus
g = group(); C1 = (.30, .30); prof = [(TR, TY), SHO, BUL, BEAD, LIP]; L = [0.]
for p, q in zip(prof, prof[1:]): L.append(L[-1] + math.dist(p, q))
qr = [.29 - (.29 - .162) * l / L[-1] for l in L]; du = lambda q, a: (C1[0] + q * math.cos(a), C1[1] + q * math.sin(a))
for k in range(S):
    a, b = ang[k], ang[k + 1]
    for i in range(4):
        P, Q = prof[i], prof[i + 1]
        g.append(face([pol(P[0], a, P[1]), pol(P[0], b, P[1]), pol(Q[0], b, Q[1]), pol(Q[0], a, Q[1])], [du(qr[i], a), du(qr[i], b), du(qr[i + 1], b), du(qr[i + 1], a)], 0, pol(.3, (a + b) / 2, .6)))
# the dish's wall: a strip
g = group()
for k in range(S):
    a, b = ang[k], ang[k + 1]; u0, u1 = .02 + .96 * k / S, .02 + .96 * (k + 1) / S
    g.append(face([pol(LIP[0], a, LIP[1]), pol(LIP[0], b, LIP[1]), pol(WELL[0], b, WELL[1]), pol(WELL[0], a, WELL[1])], [(u0, .985), (u1, .985), (u1, .935), (u0, .935)], 0, -pol(1, (a + b) / 2, 0) + Vector((0, .3, 0))))
# the dish's floor
g = group(); df = disc_uv(C1, .148 / WELL[0])
g.append(face([pol(WELL[0], a, WELL[1]) for a in ang[:-1]], [df(WELL[0], a) for a in ang[:-1]], 0, Vector((0, 1, 0))))
# hub: 12 sides, slightly conical, and its cap
g = group()
for k in range(12):
    a, b = TAU * k / 12, TAU * (k + 1) / 12; u0, u1 = .37 + .22 * k / 12, .37 + .22 * (k + 1) / 12
    g.append(face([pol(HUBR + .012, a, DISCY), pol(HUBR + .012, b, DISCY), pol(HUBR, b, HUBY), pol(HUBR, a, HUBY)], [(u0, .62), (u1, .62), (u1, .665), (u0, .665)], 0, pol(1, (a + b) / 2, 0)))
g = group(); dh = disc_uv((.48, .765), .085 / HUBR)
g.append(face([pol(HUBR, TAU * k / 12, HUBY) for k in range(12)], [dh(HUBR, TAU * k / 12) for k in range(12)], 0, Vector((0, 1, 0))))
# spokes: six wedges from the hub to the wall, top and two sides, one texture for all
def spoke(k):
    a = TAU * (k + .5) / 6; e = Vector((-math.sin(a), 0, math.cos(a)))
    return lambda t, s, h: pol(HUBR - .01 + t * (.306 - HUBR + .01), a, DISCY - .002 + h * (.060 - .012 * t)) + e * s * (.034 - .008 * h - .006 * t)
for k in range(6):
    f = spoke(k); grp = 0 if k == 0 else 2; e = f(.5, 1, 0) - f(.5, -1, 0)
    for vs, v0, v1, out in (([(0, -1, 1), (1, -1, 1), (1, 1, 1), (0, 1, 1)], .885, .925, Vector((0, 1, 0))),
                            ([(0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0)], .858, .88, e), ([(0, -1, 0), (1, -1, 0), (1, -1, 1), (0, -1, 1)], .858, .88, -e)):
        u0, u1 = (.36, .47) if out is not -e else (.48, .59)
        if (out - -e).length < 1e-6: u0, u1 = .48, .59
        vv = (v0, v0, v1, v1); group().append(face([f(*c) for c in vs], [(u0, vv[0]), (u1, vv[1]), (u1, vv[2]), (u0, vv[3])], grp, out))
# back of the wheel: shoulder and one flat face
g = group(); C2 = (.165, .765); r2 = .155; ib = [(TR, -TY), (.500, -.425)]
for k in range(S):
    a, b = ang[k], ang[k + 1]; f2 = lambda q, a: (C2[0] + r2 * q * math.cos(a), C2[1] + r2 * q * math.sin(a))
    g.append(face([pol(*(ib[0][0], a, ib[0][1])), pol(ib[0][0], b, ib[0][1]), pol(ib[1][0], b, ib[1][1]), pol(ib[1][0], a, ib[1][1])], [f2(1, a), f2(1, b), f2(.86, b), f2(.86, a)], 0, pol(1, (a + b) / 2, -1)))
g.append(face([pol(.5, a, -.425) for a in ang[:-1]], [f2(.86, a) for a in ang[:-1]], 0, Vector((0, -1, 0))))
# tread base: quarter by quarter on the same place
for q4 in range(4):
    g = group()
    for k in range(S // 4):
        a, b = ang[q4 * 6 + k], ang[q4 * 6 + k + 1]; u0, u1 = .62 + .36 * k / 6, .62 + .36 * (k + 1) / 6
        g.append(face([pol(TR, a, -TY), pol(TR, b, -TY), pol(TR, b, TY), pol(TR, a, TY)], [(u0, .015), (u1, .015), (u1, .305), (u0, .305)], 1 if q4 == 0 else 2, pol(1, (a + b) / 2, 0)))
# lugs
for q4 in range(4):
    for j in range(6):
        f = lug(q4 * 3 + j // 2, 1 if j % 2 == 0 else -1); y0 = .325 + j * .101; sd = f(.5, 1, .5) - f(.5, -1, .5); sy = Vector((0, 1 if j % 2 == 0 else -1, 0)); grp = 1 if q4 == 0 else 2
        rad = f(.5, 0, 1); rad = Vector((rad.x, 0, rad.z)); x0, x1 = .655, .935
        for vs, (ua, va, ub, vb), out in (([(0, -1, 1), (1, -1, 1), (1, 1, 1), (0, 1, 1)], (x0, y0 + .026, x1, y0 + .070), rad), ([(0, -1, 0), (1, -1, 0), (1, -1, 1), (0, -1, 1)], (x0, y0, x1, y0 + .022), -sd),
                                          ([(0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0)], (x0, y0 + .074, x1, y0 + .096), sd),
                                          ([(1, -1, 0), (1, 1, 0), (1, 1, 1), (1, -1, 1)], (.94, y0 + .026, .985, y0 + .070), sy + rad * .2), ([(0, 1, 0), (0, -1, 0), (0, -1, 1), (0, 1, 1)], (.612, y0 + .026, .650, y0 + .070), -sy)):
            group().append(face([f(*c) for c in vs], [(ua, va), (ub, va), (ub, vb), (ua, vb)], grp, out))
for g in islands: bmesh.ops.remove_doubles(low, verts=list({v for f in g for v in f.verts}), dist=1e-5)
bmesh.ops.triangulate(low, faces=low.faces)
print("RESULT tris", len(low.faces))
full = new("low", low); me = full.data
grp = np.array([d.value for d in me.attributes["grp"].data])
bb = bmesh.new(); bb.from_mesh(me); lay = bb.faces.layers.int["grp"]; bmesh.ops.delete(bb, geom=[f for f in bb.faces if f[lay] == 2], context="FACES"); bake_low = new("bakelow", bb)
for p in bake_low.data.polygons: p.use_smooth = True

# ---------------------------------------------------------------- high, one object per material
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mat(name, idc):
    m = bpy.data.materials.new(name); m["id"] = idc; return m
IDS = {"rubber": 0, "lugs": 1, "steel": 2, "yellow": 3, "dark": 4, "red": 5, "bolt": 6}; H = []


def lathe(name, pts, disp=None, seg=360):
    """pts dense (r, y); disp(r, y, theta) = height along the profile's outward normal"""
    pts = np.array(pts, float); t = np.gradient(pts, axis=0); n = np.c_[t[:, 1], -t[:, 0]]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    th = np.arange(seg) * TAU / seg; r = np.repeat(pts[:, :1], seg, 1); y = np.repeat(pts[:, 1:], seg, 1); h = disp(r, y, th[None]) if disp else 0
    r = r + n[:, :1] * h; y = y + n[:, 1:] * h; V = np.stack([r * np.cos(th), y, r * np.sin(th)], -1).reshape(-1, 3); F = []
    for i in range(len(pts) - 1):
        for k in range(seg): F.append((i * seg + k, (i + 1) * seg + k, (i + 1) * seg + (k + 1) % seg, i * seg + (k + 1) % seg))
    m = bpy.data.meshes.new(name); m.from_pydata(V.tolist(), [], F); m.polygons.foreach_set("use_smooth", [True] * len(F)); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o); return o


def dense(pts, step=.003):
    o = [np.array(pts[0], float)]
    for a, b in zip(pts, pts[1:]):
        n = max(1, int(math.dist(a, b) / step)); o += [np.array(a) + (np.array(b) - np.array(a)) * i / n for i in range(1, n + 1)]
    return np.array(o)
def rounded(pts, k=3, step=.003):
    d = dense(pts, step)
    for _ in range(k): d[1:-1] = (d[:-2] + 2 * d[1:-1] + d[2:]) / 4
    return d
def add(o, m): o["m"] = m; H.append(o); return o
def side_disp(r, y, th):  # two raised rings, ribs towards the shoulder, a groove at the bead
    h = .006 * (ss(.446, .449, r) - ss(.456, .459, r)) + .005 * (ss(.384, .387, r) - ss(.396, .399, r))
    rib = ss(.25, .6, np.cos(th * 48)) ; h = h + .007 * rib * ss(.468, .473, r) * (1 - ss(.502, .508, r))
    return h - .007 * (1 - ss(.356, .366, r))
back = [(.001, -.30), (.20, -.30), (.23, -.41), (.30, -.42), (.34, -.40), (.36, -.43), (.43, -.440), (.500, -.425), (TR, -TY)]
add(lathe("htyre", rounded([(TR, -TY), (TR, TY), SHO, BUL, BEAD]), side_disp), "rubber")
add(lathe("hback", rounded([(p[0], max(p[1], -.434)) for p in back[4:]])[:]), "rubber"); add(lathe("hback2", rounded(back[:5])), "dark")
# the lip: steel outside, the yellow ring set into it
add(lathe("hlip", rounded([(.356, .425), (.352, .437), (.343, .441), (.340, .437)], 2, .0015)), "steel")
add(lathe("hring", rounded([(.341, .436), (.338, .4375), (.326, .4375), (.3235, .435)], 1, .0015)), "yellow")
add(lathe("hlip2", rounded([(.3245, .434), (.322, .4395), (.317, .4385), (.3145, .425), (.296, .333), (.290, .3255)], 2, .0015), lambda r, y, th: -.005 * (ss(.35, .355, y) - ss(.405, .41, y)) * ss(-.1, .1, np.cos(th * 24))), "steel")
# floor with slots between the spokes
def slots(r, y, th):
    d = np.abs((th / TAU * 6 + 0) % 1 - .5) * TAU / 6 * r     # 0 on a spoke's middle
    s = np.minimum(d - .058, np.minimum(r - .168, .262 - r)); return -.030 * ss(-.001, .004, s) + .004 * (ss(.272, .275, r) - ss(.283, .286, r))
add(lathe("hfloor", dense([(.2915, DISCY), (.12, DISCY)], .0015), lambda r, y, th: slots(r, y, th), 720), "dark")


def block(name, f, t0, t1, s0, s1, h0, h1, w, m, n=4):
    """a bevelled box in the coordinates of f, cut finely along so that it follows it"""
    bm = bmesh.new(); vs = {}
    for i, t in enumerate((t0, t1)):
        for j, s in enumerate((s0, s1)):
            for l, h in enumerate((h0, h1)): vs[i, j, l] = bm.verts.new(f(t, s, h))
    for q in (((0, 0, 0), (0, 1, 0), (0, 1, 1), (0, 0, 1)), ((1, 0, 0), (1, 0, 1), (1, 1, 1), (1, 1, 0)), ((0, 0, 0), (0, 0, 1), (1, 0, 1), (1, 0, 0)), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)), ((0, 0, 1), (0, 1, 1), (1, 1, 1), (1, 0, 1)), ((0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0))):
        bm.faces.new([vs[c] for c in q])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=w, segments=n, profile=.5, affect="EDGES", clamp_overlap=True)
    for p in bm.faces: p.smooth = True
    o = new(name, bm); md = o.modifiers.new("wn", "WEIGHTED_NORMAL"); md.keep_sharp = False; return add(o, m)
for k in range(12):
    for side in (1, -1):
        f = lug(k, side); block("hl", f, 0, 1, -1, 1, 0, .60, .005, "lugs")
        block("hl", f, 0, 1, -1, -.10, .4, 1, .006, "lugs"); block("hl", f, 0, 1, .10, 1, .4, 1, .006, "lugs")
for k in range(6):
    f = spoke(k); block("hs", f, 0, 1, -1, 1, 0, 1, .005, "steel"); block("hsr", f, .22, .80, -.42, .42, .8, 1.10, .003, "dark")
# hub: red cap with a raised rim, bolts, a steel middle
add(lathe("hhub", rounded([(HUBR + .012, DISCY - .01), (HUBR + .001, HUBY - .006), (HUBR - .006, HUBY), (.105, HUBY), (.101, HUBY - .010), (.052, HUBY - .010), (.050, HUBY - .010)], 2, .0015)), "red")
add(lathe("hmid", rounded([(.050, HUBY - .012), (.048, HUBY + .002), (.042, HUBY + .005), (.020, HUBY + .005), (.017, HUBY), (.0005, HUBY)], 2, .0015)), "steel")
def bolt(c, r, h, sides=6):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=r * .92, depth=h); bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r * .14, segments=3, profile=.5, affect="EDGES")
    for v in bm.verts: v.co = Vector((v.co.x, v.co.z, v.co.y)) + c
    for p in bm.faces: p.smooth = True
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bm.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
    o = new("xb", bm); o.modifiers.new("wn", "WEIGHTED_NORMAL"); add(o, "bolt")
for k in range(6): bolt(pol(.077, TAU * k / 6, HUBY - .006), .0125, .018)
for k in range(12): bolt(pol(.277, TAU * (k + .5) / 12 + 0, DISCY + .002), .0085, .012)

# ---------------------------------------------------------------- bake
sc.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = 8; sc.cycles.use_denoising = False
bk = sc.render.bake; bk.use_selected_to_active = True; bk.cage_extrusion = .030; bk.max_ray_distance = .06; bk.margin = 12
lm = bpy.data.materials.new("low"); lm.use_nodes = True; bake_low.data.materials.clear(); bake_low.data.materials.append(lm); tn = lm.node_tree.nodes.new("ShaderNodeTexImage"); lm.node_tree.nodes.active = tn
for a in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission", "visible_volume_scatter"): setattr(bake_low, a, False)
full.hide_render = True
# one high object, its weighted normals kept: the bakes start at once instead of after minutes
for o in H: o.data.materials.clear(); o.data.materials.append(bpy.data.materials.get("H" + o["m"]) or bpy.data.materials.new("H" + o["m"]))
bpy.ops.object.select_all(action="DESELECT")
for o in H: o.select_set(True)
bpy.context.view_layer.objects.active = H[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); H = [bpy.context.view_layer.objects.active]
def hi_mats(kind):
    for name, idc in IDS.items():
        m = bpy.data.materials.get("H" + name) or bpy.data.materials.new("H" + name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; out = N("ShaderNodeOutputMaterial"); em = N("ShaderNodeEmission"); nt.links.new(em.outputs[0], out.inputs[0])
        if kind == "id": em.inputs[0].default_value = ((idc + 1) / 10, 0, 0, 1)
        elif kind == "pos": g = N("ShaderNodeNewGeometry"); nt.links.new(g.outputs["Position"], em.inputs[0])
        elif kind == "ao": a = N("ShaderNodeAmbientOcclusion"); a.samples = 4; a.inputs["Distance"].default_value = .10; nt.links.new(a.outputs["AO"], em.inputs[0])
        elif kind == "edge":
            b = N("ShaderNodeBevel"); b.samples = 4; b.inputs["Radius"].default_value = .009; g = N("ShaderNodeNewGeometry"); d = N("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"
            nt.links.new(b.outputs[0], d.inputs[0]); nt.links.new(g.outputs["Normal"], d.inputs[1]); nt.links.new(d.outputs["Value"], em.inputs[0])
def bake(kind, samples):
    im = bpy.data.images.new(kind, size, size, float_buffer=True, is_data=True); tn.image = im; sc.cycles.samples = samples; hi_mats("id" if kind == "normal" else kind)
    bpy.ops.object.select_all(action="DESELECT")
    for o in H: o.select_set(True)
    bake_low.select_set(True); bpy.context.view_layer.objects.active = bake_low
    bpy.ops.object.bake(type="NORMAL" if kind == "normal" else "EMIT"); a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(size, size, 4)[..., :3]
Nm = bake("normal", 4); Id = np.rint(bake("id", 1)[..., 0] * 10 - 1).astype(int); Po = bake("pos", 1); Ao = bake("ao", 6)[..., 0]; Ed = 1 - bake("edge", 6)[..., 0]
print("RESULT baked, texels per part", {k: int((Id == v).sum()) for k, v in IDS.items()}, "none", int((Id < 0).sum()), "edge p99", np.percentile(Ed, 99).round(3), "ao", np.percentile(Ao, [5, 50, 95]).round(2))
np.savez_compressed(W + "karten.npz", n=Nm.astype(np.float16), id=Id.astype(np.int8), p=Po.astype(np.float32), ao=Ao.astype(np.float16), ed=Ed.astype(np.float16))
# ---------------------------------------------------------------- the mesh out
me.calc_loop_triangles(); ud = me.uv_layers.active.data; cn = me.corner_normals; V, Nn, U = [], [], []
for t in me.loop_triangles:
    for l in t.loops: V.append(me.vertices[me.loops[l].vertex_index].co[:]); Nn.append(cn[l].vector[:]); U.append((ud[l].uv[0], 1 - ud[l].uv[1]))
np.savez(W + "rad.npz", p=np.array(V), n=np.array(Nn), uv=np.array(U)); print("RESULT out", len(V) // 3, np.array(V).min(0).round(3), np.array(V).max(0).round(3))
for o in H + [bake_low]: bpy.data.objects.remove(o)
full.select_set(True); bpy.ops.export_scene.gltf(filepath=W + "rad.glb", use_selection=True)
