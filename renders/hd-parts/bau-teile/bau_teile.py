"""Kit for hand-built BUILDINGS on top of rad/baukasten.py (whose Kit, Frame, skin, plate, solid ... are all there) and the parts buildings share.
What differs from a machine: faces hidden under plates are taken out of the game's mesh or get few texels, islands are packed anew at an even density, one
more paint id "screen" (glowing green), shades and rounded edges at a building's size. Metres in the node's space: x forward, y right, z up (left-handed).
A modell.py:   import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import *
               def build(k): k.group("wall", mirror=True); ...
               main("<texture>", "<folder>/<piece>", build)"""
import bpy, bmesh, math, os, sys, time, numpy as np
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import baukasten as B
from baukasten import Frame
W = "C:/Projekte/machines/renders/hd-parts/"; FAR = 120.
B.IDS.setdefault("screen", 11); B.LOOK.setdefault("screen", ((.05, .30, .05), .4, 0))


class Kit(B.Kit):
    def group(s, name, mirror=False, **kw):
        super().group(name, mirror=mirror, **kw); s.g["off"] = V((FAR * (len(s.groups) - 1), 0, 0)); s.g["dens"] = []; s.fine = 1.

    def solid(s, *a, **kw):
        """(k.g["boden"] = -99 after k.group(...) for a node whose own z = 0 is not the ground: faces looking down stay;  k.g["proben"] = 15: looks more closely before a strip under a narrow joint is taken for hidden)   k.fine = <share> before a part: its share of texels (1 normal, .5 for things nobody looks at)"""
        n = len(s.g["low"].faces); super().solid(*a, **kw); s.g["dens"] += [s.fine] * (len(s.g["low"].faces) - n)

    def run(s, size=2048, ext=.13, dist=.32, ao=.45, edge=.05, reach=.22, wide=1.5):
        """reach: how far wear creeps from an edge; ao, wide: near and wide shade; all metres"""
        sc = bpy.context.scene; [os.remove(s.out + q) for q in ("weit.npy",) if os.path.exists(s.out + q)]; objs = []; tris = {}; gone = 0
        for g in s.groups:
            b = g["low"]; L = b.faces.layers.float.new("dens"); b.faces.ensure_lookup_table()
            for f, d in zip(b.faces, g["dens"]): f[L] = d
            if g["mirror"]: bmesh.ops.bisect_plane(b, geom=list(b.verts) + list(b.edges) + list(b.faces), plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True, dist=1e-5)
            bmesh.ops.triangulate(b, faces=b.faces); bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_area() < 1e-6], context="FACES"); b.faces.ensure_lookup_table(); b.faces.index_update()
            # what lies under a plate or on the ground is never seen: out with it, or few texels
            tree = BVHTree.FromBMesh(b); rng = np.random.default_rng(1); dead = []
            for f in b.faces:
                P = [v.co for v in f.verts]; n = f.normal; hit = 0; A = f.calc_area(); m = (24 if A < 2 else 60) * g.get("proben", 1); R = np.concatenate([rng.dirichlet((.6, .6, .6), m), np.eye(3) * .97 + .01])
                for u in R:
                    p = P[0] * u[0] + P[1] * u[1] + P[2] * u[2] + n * .004
                    if p.z < g.get("boden", .015) and n.z < -.5 or tree.ray_cast(p, n, .34)[0] is not None: hit += 1
                c = hit / len(R)
                if c > .995: dead.append(f)
                elif c > .5: f[L] *= 1 - .75 * c
            gone += len(dead); bmesh.ops.delete(b, geom=dead, context="FACES"); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
            for v in b.verts: v.co += g["off"]
            for f in b.faces: f.smooth = True
            me = bpy.data.meshes.new(g["name"]); b.to_mesh(me); b.free(); o = bpy.data.objects.new(g["name"], me); sc.collection.objects.link(o); objs.append(o); tris[g["name"]] = len(me.polygons) * (2 if g["mirror"] else 1)
        print("RESULT triangles", tris, "hidden ones out", gone)
        bpy.ops.object.select_all(action="DESELECT")
        for i, o in enumerate(objs): o.select_set(True); o.data.attributes.new("grp", "INT", "FACE").data.foreach_set("value", [i] * len(o.data.polygons))
        low = objs[0]; bpy.context.view_layer.objects.active = low
        if len(objs) > 1: bpy.ops.object.join()
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(44), island_margin=0, area_weight=0., correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.seams_from_islands(mark_seams=True, mark_sharp=True); bpy.ops.object.mode_set(mode="OBJECT"); s.spread(low); s.pack(low, size)
        md = low.modifiers.new("w", "WEIGHTED_NORMAL"); md.keep_sharp = True; bpy.ops.object.modifier_apply(modifier="w")
        bpy.ops.object.select_all(action="DESELECT")
        for o in s.high: o.select_set(True)
        bpy.context.view_layer.objects.active = s.high[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); hi = bpy.context.view_layer.objects.active
        sc.render.engine = "CYCLES"
        try:
            pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
            for d in pr.devices: d.use = d.type == "OPTIX"
            sc.cycles.device = "GPU"
        except Exception as e: print("RESULT on the processor", e); sc.cycles.device = "CPU"
        sc.render.threads_mode = "FIXED"; sc.render.threads = 6; bk = sc.render.bake; bk.use_selected_to_active = True; bk.cage_extrusion = ext; bk.max_ray_distance = dist
        m = bpy.data.materials.new("low"); m.use_nodes = True; low.data.materials.clear(); low.data.materials.append(m); tn = m.node_tree.nodes.new("ShaderNodeTexImage"); m.node_tree.nodes.active = tn
        for a in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission", "visible_volume_scatter"): setattr(low, a, False)

        def mats(kind):
            for name, i in B.IDS.items():
                h = bpy.data.materials["H" + name]; h.use_nodes = True; nt = h.node_tree; nt.nodes.clear(); N = nt.nodes.new; em = N("ShaderNodeEmission"); nt.links.new(em.outputs[0], N("ShaderNodeOutputMaterial").inputs[0]); geo = N("ShaderNodeNewGeometry")
                if kind == "id": c = N("ShaderNodeCombineColor"); c.inputs[0].default_value = (i + 1) / 20; at = N("ShaderNodeAttribute"); at.attribute_name = "piece"; nt.links.new(at.outputs["Fac"], c.inputs[1]); nt.links.new(c.outputs[0], em.inputs[0])
                elif kind in ("pos", "nor"): nt.links.new(geo.outputs["Position" if kind == "pos" else "Normal"], em.inputs[0])
                elif kind in ("ao", "wide"): a = N("ShaderNodeAmbientOcclusion"); a.samples = 8; a.inputs["Distance"].default_value = ao if kind == "ao" else wide; nt.links.new(a.outputs["AO"], em.inputs[0])
                elif kind in ("edge", "reach"): b = N("ShaderNodeBevel"); b.samples = 10; b.inputs["Radius"].default_value = edge if kind == "edge" else reach; d = N("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; nt.links.new(b.outputs[0], d.inputs[0]); nt.links.new(geo.outputs["Normal"], d.inputs[1]); nt.links.new(d.outputs["Value"], em.inputs[0])

        def bake(kind, n):
            im = bpy.data.images.new(kind, size, size, float_buffer=True, is_data=True); tn.image = im; sc.cycles.samples = n; mats("id" if kind == "normal" else kind); bpy.ops.object.select_all(action="DESELECT"); hi.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low
            bk.margin = 2 if kind == "id" else 8; t0 = time.time(); bpy.ops.object.bake(type="NORMAL" if kind == "normal" else "EMIT"); print(kind, round(time.time() - t0, 1), "s"); a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(size, size, 4)[..., :3]
        q = bake("id", 1); D = dict(id=np.rint(q[..., 0] * 20 - 1).astype(np.int8), piece=q[..., 1].astype(np.float16), n=bake("normal", 4).astype(np.float16), p=bake("pos", 1), wn=bake("nor", 1).astype(np.float16), ao=bake("ao", 16)[..., 0].astype(np.float16), ed=(1 - bake("edge", 16)[..., 0]).astype(np.float16))
        G_ = np.rint(D["p"][..., 0] / FAR); D["p"][..., 0] -= G_ * FAR; np.savez(s.out + "karten.npz", stripe=np.array([*s.stripe[0], s.stripe[1]]), **D)
        e = np.degrees(np.arccos(np.clip(bake("reach", 32)[..., 0], -1, 1))) / 45; np.savez(s.out + "karten2.npz", kante=np.clip(e, 0, 1.5).astype(np.float16), ao=bake("wide", 32)[..., 0].astype(np.float16), gruppe=G_.astype(np.int8), reach=reach, dichte=s.tpm)
        print("RESULT baked", {k: int((D["id"] == v).sum()) for k, v in B.IDS.items() if (D["id"] == v).any()}, "empty", round(float((D["id"] < 0).mean()), 2))
        me = low.data; me.calc_loop_triangles(); cn = np.array([c.vector[:] for c in me.corner_normals]); uv = np.array([u.uv[:] for u in me.uv_layers.active.data]); co = np.array([v.co[:] for v in me.vertices]); vi = np.array([l.vertex_index for l in me.loops]); grp = np.array([d.value for d in me.attributes["grp"].data]); T = np.array([t.loops[:] for t in me.loop_triangles]); tg = np.array([grp[t.polygon_index] for t in me.loop_triangles])
        for i, g in enumerate(s.groups):
            L = T[tg == i].ravel(); P = co[vi[L]] - np.array(g["off"]); N_ = cn[L]; U = uv[L] * [1, -1] + [0, 1]
            if g["mirror"]: F = np.array([1, -1, 1.]); P, N_, U = np.r_[P, P * F], np.r_[N_, N_ * F], np.r_[U, U]
            np.savez(s.out + g["name"] + ".npz", p=P, n=N_, uv=U); print("RESULT", g["name"], len(P) // 3, P.min(0).round(2), P.max(0).round(2))

    def spread(s, low):
        """every island true to size, those mostly hidden smaller"""
        b = bmesh.new(); b.from_mesh(low.data); U = b.loops.layers.uv.active; L = b.faces.layers.float["dens"]; seen = set(); b.faces.ensure_lookup_table()
        for f0 in b.faces:
            if f0.index in seen: continue
            isl = [f0]; seen.add(f0.index); i = 0
            while i < len(isl):
                for e in isl[i].edges:
                    if e.seam: continue
                    for g in e.link_faces:
                        if g.index not in seen: seen.add(g.index); isl.append(g)
                i += 1
            A = sum(f.calc_area() for f in isl); ua = 0
            for f in isl: q = [l[U].uv for l in f.loops]; ua += abs((q[1] - q[0]).cross(q[2] - q[0])) / 2
            d = sum(f.calc_area() * f[L] for f in isl) / A; k = math.sqrt(A / max(ua, 1e-12)) * d; c = sum((l[U].uv for f in isl for l in f.loops), V((0, 0))) / (3 * len(isl))
            for f in isl:
                f[L] = d
                for l in f.loops: l[U].uv = (l[U].uv - c) * k * .01
        b.to_mesh(low.data); b.free()

    def pack(s, low, size):
        bpy.context.view_layer.objects.active = low; low.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", scale=True, margin_method="FRACTION", margin=3.2 / size, shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT")
        me = low.data; me.calc_loop_triangles(); uv = np.array([u.uv[:] for u in me.uv_layers.active.data]); T = np.array([t.loops[:] for t in me.loop_triangles]); q = uv[T]; ua = np.abs(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])) / 2; A = np.array([t.area for t in me.loop_triangles]); d = np.array([me.attributes["dens"].data[t.polygon_index].value for t in me.loop_triangles]); w = d > .95
        s.tpm = float(math.sqrt(ua[w].sum() / A[w].sum()) * size); print("RESULT texels a metre", round(s.tpm), "at", size, "| sheet used", round(float(ua.sum()), 2), "| area seen", round(float(A[w].sum())), "m2, half hidden", round(float(A[~w].sum())), "m2")


def main(name, folder, build, **kw):
    a = sys.argv[sys.argv.index("--") + 1:]; k = Kit(name, W + folder + "/bau/"); k.mid = V((0, 0, 0)); k.fine = 1.; build(k); k.run(int(a[0]), **kw)


# ================================================================ small helpers
def quad(o, u, v, out):
    """frame with its origin at o, a along u, b along v, both made unit length"""
    return Frame(o, V(u).normalized(), V(v).normalized(), out)


def wall_frame(a, b, c, d, out=None):
    """frame of a wall with the corners a, b (foot, left to right), c, d (top, right to left): a runs along the foot from its middle, b up from the foot; returns frame, half foot, half top, height"""
    a, b, c, d = map(V, (a, b, c, d)); u = (b - a).normalized(); o = (a + b) / 2; m = (c + d) / 2 - o; v = m - u * m.dot(u); h = v.length; v.normalize(); n = u.cross(v); return Frame(o, u, v, out or n), (b - a).length / 2, (c - d).length / 2, h


def wall(a, b, c, d, out=None):
    """like wall_frame, for walls that lean to one side: frame, the wall's own outline on it [(a, b) x 4], its height. Lay plates with courses(k, F, outline, cuts, rows)"""
    F, h0, h1, h = wall_frame(a, b, c, d, out); q = [((V(p) - F.o).dot(F.u), (V(p) - F.o).dot(F.v)) for p in (a, b, c, d)]; return F, q, h


def cut(poly, ax, lo=None, hi=None):
    """the part of a 2D outline with lo <= coordinate <= hi"""
    P = [tuple(p) for p in poly]
    for sg, lim in ((1, lo), (-1, None if hi is None else -hi)):
        if lim is None: continue
        Q = []
        for i, p in enumerate(P):
            q = P[(i + 1) % len(P)]; d, e = sg * p[ax] - lim, sg * q[ax] - lim
            if d >= -1e-9: Q.append(p)
            if (d > 1e-9 and e < -1e-9) or (d < -1e-9 and e > 1e-9): t = d / (d - e); Q.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        P = Q
    return P


def shrink(poly, d):
    """an outline (convex or not, counted either way round) with every side moved in by d"""
    n = len(poly); A = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)); s = 1 if A > 0 else -1; L = []
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]; l = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / l * s, (x1 - x0) / l * s; L.append((nx, ny, nx * x0 + ny * y0 + d))
    out = []
    for i in range(n):
        a, b = L[i - 1], L[i]; det = a[0] * b[1] - a[1] * b[0]
        out.append((poly[i][0] + b[0] * d, poly[i][1] + b[1] * d) if abs(det) < 1e-6 else ((a[2] * b[1] - a[1] * b[2]) / det, (a[0] * b[2] - a[2] * b[0]) / det))
    return out


# ================================================================ the shared parts
def armour(k, F, poly, h=.16, mat="red", gap=.05, bolts=0., bolt_in=.32, h0=-.03, keep=None, **kw):
    """one heavy armour plate on frame F with the outline poly [(a, b)..]: drawn in by gap, h thick; bolts: radius of a bolt in every corner (map only), on a narrow plate one in place of two; keep(a, b): whether a bolt may sit there"""
    q = shrink(poly, gap); k.plate(F, q, h, mat, h0=h0, **{"wh": .035, **kw})
    if bolts:
        at = []
        for p in shrink(q, bolt_in):
            i = next((i for i, o in enumerate(at) if math.dist(o[:2], p) < .62), None)
            if i is None: at.append((*p, 1))
            else: a, b, n = at[i]; at[i] = ((a * n + p[0]) / (n + 1), (b * n + p[1]) / (n + 1), n + 1)
        for a, b, _ in at:
            if keep is None or keep(a, b): bolt(k, F, a, b, bolts, h)


def bolt(k, F, a, b, r=.08, h=.16, mat="steel"):
    """a big bolt on its washer, map only"""
    k.tube(F(a, b, h - .02), F(a, b, h + .018), r * 1.45, "gun", n=16, low=False, wh=.008); k.tube(F(a, b, h), F(a, b, h + .055), r, mat, n=6, r2=r * .88, low=False, wh=.012)


def courses(k, F, poly, cuts, rows, h=.16, mat="red", gap=.05, bolts=.075, **kw):
    """a wall of armour plates: rows [b0, b1, ...] are the heights of the joints, cuts[i] the upright joints of course i; mats may be a list per course"""
    for i, (b0, b1) in enumerate(zip(rows, rows[1:])):
        strip = cut(poly, 1, b0, b1); xs = [min(p[0] for p in strip) - 1, *cuts[i], max(p[0] for p in strip) + 1]
        for x0, x1 in zip(xs, xs[1:]):
            q = cut(strip, 0, x0, x1)
            if len(q) > 2: armour(k, F, q, h, mat if isinstance(mat, str) else mat[i], gap, bolts, **kw)


def vents(k, F, a0, a1, b0, b1, n=6, h=.20, frame="gun", mat="steel", upright=False, low=True, lean=.45):
    """a field of leaning slats in a thick frame, dark behind; upright: the slats stand"""
    if upright: F = Frame(F.o, F.v, F.u, F.n); a0, a1, b0, b1 = b0, b1, a0, a1
    w = .16; k.rect(F, a0, a1, b0, b1, .02, "hole", h0=-.05, wh=.004); p = (b1 - b0) / n
    for x0, x1, y0, y1 in ((a0 - w, a1 + w, b0 - w, b0), (a0 - w, a1 + w, b1, b1 + w), (a0 - w, a0, b0, b1), (a1, a1 + w, b0, b1)): k.rect(F, x0, x1, y0, y1, h, frame, h0=-.03, wh=.025)
    for i in range(n):
        b = b0 + p * i; q = [F(a0, b + p * .06, h * .92), F(a1, b + p * .06, h * .92), F(a1, b + p * (.06 + .62), h * lean), F(a0, b + p * (.06 + .62), h * lean)]; m = F.n * .05; k.loft([[v - m for v in q], q], mat, cap0=False, wh=min(.02, p * .12), low=low)


def lamp_strip(k, F, a0, a1, b0, b1, h=.16, frame="gun", low=True, w=.12):
    """a glowing field in a frame"""
    k.rect(F, a0 - w, a1 + w, b0 - w, b1 + w, h, frame, h0=-.03, cut=w * .8, wh=.03, low=low); k.rect(F, a0, a1, b0, b1, h + .03, "lamp", h0=h - .02, cut=min(a1 - a0, b1 - b0) * .18, wh=.02, low=False)


def door_frame(k, F, half, top, w=.55, h=.45, depth=.5, corner=.7, mat="gun", stripes=True, foot=0., lamps=True, sill=False):
    """a portal round an opening |a| < half, foot < b < top, its upper corners cut by corner: a folded thick frame, standing h proud and reaching depth into the wall; warning stripes on its posts, two lamps above"""
    I = [(half, foot), (half, top - corner), (half - corner, top), (-half + corner, top), (-half, top - corner), (-half, foot)]; o = corner + w * .59; O = [(half + w, foot), (half + w, top + w - o), (half + w - o, top + w), (-half - w + o, top + w), (-half - w, top + w - o), (-half - w, foot)]
    c = .10; mid = lambda t, z: [F(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z) for p, q in zip(I, O)]; t = c / w
    R = [mid(0, -depth), mid(0, h - c), mid(t, h), mid(1 - t, h), mid(1, h - c), mid(1, -.05)]
    faces = [(r * 6 + i, r * 6 + i + 1, (r + 1) % 6 * 6 + i + 1, (r + 1) % 6 * 6 + i) for r in range(6) for i in range(5)] + [tuple(r * 6 for r in range(6)), tuple(r * 6 + 5 for r in range(6))]
    k.solid([p for r in R for p in r], faces, mat, hide=[*range(25, 30), *(() if foot > .05 else (30, 31))], wh=.03, fold=1.)
    for s in (1, -1):
        if stripes: a0, a1 = sorted((s * (half + t * w + .05), s * (half + w - t * w - .05))); k.rect(F, a0, a1, foot + .15, top - corner - .25, h + .03, "stripe", h0=h - .02, wh=.012, low=False)
        if lamps: a0, a1 = sorted((s * (half - corner - .25), s * (half - corner - 1.15))); k.rect(F, a0, a1, top + w * .30, top + w * .70, h + .05, "lamp", h0=h - .02, cut=.05, wh=.02, low=False)
    for a in (-.9, 0, .9): bolt(k, F, a * (half - corner - 1.4) if half > 2.2 else a * .3, top + w * .5, .06, h)


def recess(k, F, half, top, depth, corner=.7, foot=0., back=True, mat="hole", back_out=0.):
    """the way in: floor-less box going depth into the building, seen from inside, dark at its end"""
    I = [(half, foot), (half, top - corner), (half - corner, top), (-half + corner, top), (-half, top - corner), (-half, foot)]; t = .08; c = (0, top / 2)
    for i in range(5):
        p, q = I[i], I[i + 1]; n = V((q[1] - p[1], -(q[0] - p[0]))).normalized(); n = n if n.dot(V((c[0] - p[0], c[1] - p[1]))) < 0 else -n; k.loft([[F(*p, 0), F(*q, 0), F(*q, -depth), F(*p, -depth)], [F(p[0] + n.x * t, p[1] + n.y * t, 0), F(q[0] + n.x * t, q[1] + n.y * t, 0), F(q[0] + n.x * t, q[1] + n.y * t, -depth), F(p[0] + n.x * t, p[1] + n.y * t, -depth)]], mat, cap1=False, wh=.01)
    if back: k.plate(F, I, -depth + .02, mat, h0=-depth - .05, wh=.01)


def pipe(k, pts, r=.3, mat="gun", n=12, rings=(), ring="steel", bend=.0, low=True, cap=(True, True), seg=3, wh=.02):
    """a round pipe through pts, its corners rounded with radius bend (seg steps each); rings: places as shares of the straight pieces [(piece, share)...], collars of ring metal"""
    P = [V(p) for p in pts]; path = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]; d0, d1 = (a - b).normalized(), (c - b).normalized(); ang = d0.angle(d1); t = min(bend / max(math.tan(ang / 2), .05), (a - b).length * .48, (c - b).length * .48)
        if bend <= 0 or ang > 3.05: path.append(b); continue
        p0, p1 = b + d0 * t, b + d1 * t; path += [(p0 * (1 - s) ** 2 + b * 2 * s * (1 - s) + p1 * s * s) for s in [j / seg for j in range(seg + 1)]]
    path.append(P[-1]); R = []; e = (path[1] - path[0]).orthogonal().normalized()
    for i, p in enumerate(path):
        d0 = (p - path[i - 1]).normalized() if i else (path[1] - p).normalized(); d1 = (path[i + 1] - p).normalized() if i < len(path) - 1 else d0; d = (d0 + d1).normalized(); q = 1 / max(.6, d.dot(d0)); e = (e - d * e.dot(d)).normalized(); f = d.cross(e); nn = (d1 - d0)
        ring_ = [e * math.cos(2 * math.pi * j / n) * r + f * math.sin(2 * math.pi * j / n) * r for j in range(n)]
        if nn.length > 1e-4: nn.normalize(); ring_ = [w + nn * w.dot(nn) * (q - 1) for w in ring_]
        R.append([p + w for w in ring_])
    k.loft(R, mat, cap0=cap[0], cap1=cap[1], low=low, wh=wh, soft=lambda i, j: i // n == j // n or i % n == j % n)
    for i, t in rings:
        a, b = P[i], P[i + 1]; c = a.lerp(b, t); d = (b - a).normalized(); w = max(.10, r * .32); k.tube(c - d * w, c + d * w, r * 1.24, ring, n=n, low=low and r > .18, cap0=True, cap1=True, wh=.02)


def bracket(k, at, wall, along, r=.3, mat="steel"):
    """holds a pipe of radius r at the point at to the wall lying in direction wall: a strap and its foot"""
    at, w, u = V(at), V(wall).normalized(), V(along).normalized(); v = w.cross(u); q = r * 1.45
    k.loft([[at + v * a + u * b - w * r * 1.15 for a, b in ((-q, -.14), (q, -.14), (q, .14), (-q, .14))], [at + v * a + u * b + w * r * 1.6 for a, b in ((-q, -.14), (q, -.14), (q, .14), (-q, .14))]], mat, cap1=False, wh=.03)


def bundle(k, F, a, b0, b1, r=.16, n=3, pitch=.42, h=.22, mat="gun", rings=2, sides=8, low=True):
    """n upright pipes side by side on a wall from b0 to b1, with straps across"""
    for i in range(n): x = a + (i - (n - 1) / 2) * pitch; k.tube(F(x, b0, h), F(x, b1, h), r, mat, n=sides, turn=.5, low=low, wh=.012)
    w = n * pitch / 2 + .08
    for j in range(rings): y = b0 + (b1 - b0) * (j + .5) / rings; k.rect(F, a - w, a + w, y - .13, y + .13, h + r + .06, "steel", h0=-.03, wh=.025, low=low)


def ring4(x0, x1, y0, y1, z): return [V((x0, y0, z)), V((x1, y0, z)), V((x1, y1, z)), V((x0, y1, z))]


def flue(k, top, bottom, wall=.45, depth=3.2, rim=.35, mat="red", lip="gun", rise=.0):
    """the hollow head of a chimney: top, bottom are the four outer corners of its head (counted the same way) between which the sides run; a lip of metal round the mouth, soot-dark walls going down depth; leaves the outside to the caller"""
    c = sum(top, V()) / len(top); up = V((0, 0, 1)); s = lambda P, d, z: [c + (p - c) * (1 - d / max(.1, (V((p.x, p.y, 0)) - V((c.x, c.y, 0))).length * .72)) + up * z for p in P]
    k.loft([s(top, -.12, -rim), s(top, -.12, rise), s(top, wall * .75, rise + .10), s(top, wall, rise), s(top, wall, -.5)], lip, cap0=False, cap1=False, wh=.04)
    n = len(top); a, b = s(top, wall + .02, -.05), s(top, wall + .30, -depth); q = s(top, wall - .2, -.05), s(top, wall + .1, -depth)
    for i in range(n): j = (i + 1) % n; k.loft([[a[i], a[j], b[j], b[i]], [q[0][i], q[0][j], q[1][j], q[1][i]]], "hole", cap1=False, wh=.01)
    k.loft([[p - up * .1 for p in b], b], "hole", cap0=False, wh=.01)


def round_chimney(k, x, y, z0, z1, r0, r1, n=20, mat="red", bands=(.25, .6), depth=2.5, lip="gun"):
    """a round, tapered, hollow chimney with collars at the shares bands of its height"""
    R = lambda q, z: [V((x + math.cos(2 * math.pi * i / n) * q, y + math.sin(2 * math.pi * i / n) * q, z)) for i in range(n)]; at = lambda t: r0 + (r1 - r0) * t; t_ = r1 * .2
    k.loft([R(r0, z0), R(r1, z1 - .3)], mat, cap0=False, cap1=False, wh=.03); k.loft([R(r1 + .10, z1 - .55), R(r1 + .10, z1 - .06), R(r1 + .02, z1), R(r1 - t_, z1), R(r1 - t_, z1 - .4)], lip, cap0=False, cap1=False, wh=.03)
    k.loft([R(r1 - t_ + .02, z1 - .2), R(r1 - t_ - .25 * r1, z1 - depth)], "hole", cap0=False, cap1=False, wh=.01); k.loft([R(r1 - t_, z1 - depth - .1), R(r1 - t_, z1 - depth)], "hole", cap0=False, wh=.01)
    for t in bands: z = z0 + (z1 - z0) * t; k.loft([R(at(t) + .12, z - .18), R(at(t) + .12, z + .18)], lip, cap0=True, cap1=True, wh=.05)


def edge_beam(k, a, b, r=.22, mat="gun", out=(0, 0, 1), h=None, **kw):
    """a square beam along an edge or a roof's rim from a to b, its outer corners rounded"""
    a, b = V(a), V(b); d = (b - a).normalized(); o = V(out); o = (o - d * o.dot(d)).normalized(); u = d.cross(o); h = r if h is None else h
    k.loft([[p + u * x + o * y for x, y in ((-r, -h), (r, -h), (r, h), (-r, h))] for p in (a, b)], mat, **{"wh": .05, **kw})


def ladder(k, F, a, b0, b1, w=.32, h=.32, step=.42, low=True):
    """rungs a machine's height tells the scale by; keep it rare"""
    for s in (1, -1): k.rect(F, a + s * w - .045, a + s * w + .045, b0, b1, h, "steel", h0=h - .10, wh=.015, low=True)
    for i in range(int((b1 - b0) / step)): b = b0 + step * (i + .5); k.rect(F, a - w, a + w, b - .035, b + .035, h - .02, "steel", h0=h - .09, wh=.01, low=low)


def pad(k, half_x, half_y, n=2, border=.55, mark="yellow"):
    """a landing pad, flat on the ground as the original's (the game prints it on the terrain): the game's mesh is one square, its slabs, striped rim, target ring and drains are maps"""
    F = Frame((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)); P = [(-half_x, -half_y), (half_x, -half_y), (half_x, half_y), (-half_x, half_y)]; k.loft([[V((a, b, z)) for a, b in P] for z in (-.05, 0)], "gun", cap0=False, hide=(0, 1, 2, 3), wh=0)
    i = border; q = dict(low=False, wh=.02, h0=-.03)
    for x0, x1, y0, y1 in ((-half_x + .04, half_x - .04, -half_y + .04, -half_y + i), (-half_x + .04, half_x - .04, half_y - i, half_y - .04), (-half_x + .04, -half_x + i, -half_y + i + .04, half_y - i - .04), (half_x - i, half_x - .04, -half_y + i + .04, half_y - i - .04)): k.rect(F, x0, x1, y0, y1, .035, "stripe", **q)
    sx, sy = (half_x - i) * 2 / n, (half_y - i) * 2 / n
    for a in range(n):
        for b in range(n): x, y = -half_x + i + a * sx, -half_y + i + b * sy; k.rect(F, x + .05, x + sx - .05, y + .05, y + sy - .05, .03, "black", cut=.35, **q); [bolt(k, F, x + sx * u, y + sy * v, .07, .01) for u in (.14, .86) for v in (.14, .86)]
    N = 40; C = lambda r, z: [V((math.cos(2 * math.pi * j / N) * r, math.sin(2 * math.pi * j / N) * r, z)) for j in range(N)]; r = min(half_x, half_y) * .56
    k.loft([C(r, -.02), C(r, .05), C(r - .36, .05), C(r - .36, -.02)], mark, cap0=False, cap1=False, low=False, wh=.012)
    for t in range(4): c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][t]; G = Frame((c * r * .46, s * r * .46, 0), (-s, c, 0), (c, s, 0), (0, 0, 1)); k.plate(G, [(-.55, .5), (0, -.35), (.55, .5), (.55, .95), (0, .1), (-.55, .95)], .05, mark, low=False, wh=.012, h0=-.02)


# ================================================================ bodies
def face(k, pts, out, mat="black", t=.12, off=0., low=True):
    """one wall of a body, open behind it: the game's mesh gets the outer face alone (2 triangles), so a doorway or a gap never shows the inside of a box; off: moved out by so much"""
    P = [V(p) for p in pts]; n = V(); c = sum(P, V()) / len(P)
    for i, p in enumerate(P): n += (p - c).cross(P[(i + 1) % len(P)] - c)
    n.normalize(); n = n if n.dot(V(out)) > 0 else -n; m = len(P); k.loft([[p + n * (off - t) for p in P], [p + n * off for p in P]], mat, cap0=False, hide=range(m), wh=.01, low=low)


def plinth(k, a, b, out, h=.7, t=.30, mat="gun", lean=.12, ends=(True, True), blocks=0, **kw):
    """the foot of a wall from a to b (ground points): a thick metal course with a sloped top; blocks: that many feet standing out of it"""
    a, b, o = V(a), V(b), V(out); o.z = 0; o.normalize(); u = V((0, 0, 1)); prof = [(-.05, 0), (t, 0), (t, h - lean), (t - lean, h), (-.05, h)]
    k.loft([[p + o * x + u * z for x, z in prof] for p in (a, b)], mat, cap0=ends[0], cap1=ends[1], **{"wh": .04, **kw})
    for i in range(blocks):
        c = a.lerp(b, (i + .5) / blocks); d = (b - a).normalized() * .32; k.loft([[c - d + o * x + u * z for x, z in ((0, 0), (t + .16, 0), (t + .16, h * .55), (t - .05, h * .85), (0, h * .85))], [c + d + o * x + u * z for x, z in ((0, 0), (t + .16, 0), (t + .16, h * .55), (t - .05, h * .85), (0, h * .85))]], mat, wh=.035)


def porthole(k, F, a, b, r, bars=5, h=.24, mat="red", n=16, on=.0):
    """a round intake with bars across, in a thick ring; on: thickness of the plate it sits on"""
    F = Frame(F(0, 0, on), F.u, F.v, F.n)
    P = lambda q, z: [F(a + math.cos(2 * math.pi * i / n) * q, b + math.sin(2 * math.pi * i / n) * q, z) for i in range(n)]
    k.loft([P(r + .20, -.03 - on), P(r + .20, h * .55), P(r + .08, h), P(r, h), P(r, .02)], mat, cap0=False, cap1=False, wh=.03); g = max(.03, h * .62 - .09); k.loft([P(r + .02, -.02), P(r + .02, g)], "hole", cap0=False, wh=.004)      # the bars are map only: they may stand at most .13 (ext) over the disc, or the bake starts inside them
    for i in range(bars): y = (-1 + 2 * (i + .5) / bars) * .92; w = math.sqrt(max(0, 1 - y * y)) * r; d = r * .30 / bars * 2.2; k.plate(F, [(a - w, b + y * r - d), (a + w, b + y * r - d), (a + w, b + y * r + d * .5), (a - w, b + y * r + d * .5)], h * .62, "steel", h0=.0, low=False, wh=.02)
