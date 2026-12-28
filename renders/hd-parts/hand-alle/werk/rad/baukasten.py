"""Hand modelling kit for boxy machines (user 2026-12-22: "mach sie dann selber in Blender"). A machine script describes pieces once; the kit
makes the low mesh (single chamfer or sharp) and the high one (rounded edges, bolts, stripes) from the same points, unwraps, bakes
normals, occlusion, edges, position and material from high to low, paints from those and writes <group>.npz (p, n, uv) and the texture folder.
Metres in the node's own space: x forward, y right, z up. A mirrored group is modelled whole, unwrapped for y > 0 and mirrored.
A group may be repeated in the model any number of times; groups lie apart while baking.

    import baukasten as B
    k = B.Kit("resource-carrier-1", out_folder); k.group("hull", mirror=True); k.loft(rings, "red"); ...; k.run(size)"""
import bpy, bmesh, math, os, sys, time, functools, numpy as np
print = functools.partial(print, flush=True)
from mathutils import Vector
ROOT = "C:/Projekte/machines/"
IDS = {"red": 0, "black": 1, "steel": 2, "yellow": 3, "hole": 4, "stripe": 5, "lamp": 6, "rubber": 7, "gun": 8, "glass": 9, "extra": 10}      # extra: a machine's own further paint
# sRGB-like colour, roughness, metal
LOOK = {"red": ((.65, .165, .145), .62, 0), "black": ((.088, .084, .086), .62, .25), "steel": ((.38, .37, .36), .50, .7), "yellow": ((.86, .59, .07), .60, 0),
        "hole": ((.030, .028, .028), .85, 0), "stripe": ((.86, .66, .06), .60, 0), "lamp": ((1., .62, .16), .5, 0), "rubber": ((.055, .053, .052), .9, 0),
        "gun": ((.235, .23, .235), .52, .6), "glass": ((.05, .07, .08), .25, .1), "extra": ((.10, .13, .24), .60, 0)}


def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Frame:
    """a face to lay things on: point(a, b, h) = o + a u + b v + h n; u and v need not be unit, n is"""
    def __init__(s, o, u, v, out): s.o, s.u, s.v = Vector(o), Vector(u), Vector(v); n = s.u.cross(s.v).normalized(); s.n = n if n.dot(Vector(out)) > 0 else -n
    def __call__(s, a, b, h=0.): return s.o + s.u * a + s.v * b + s.n * h


class Kit:
    def __init__(s, name, out):
        bpy.ops.wm.read_factory_settings(use_empty=True); s.name, s.out = name, out.replace("\\", "/").rstrip("/") + "/"; s.tex = ROOT + f"renders/hd-parts/hand-alle/stufe/{name}/"
        os.makedirs(s.tex, exist_ok=True); s.groups = []; s.high = []; s.n = 0; s.stripe = ((1, 0, 1), .30)
        for m in IDS: bpy.data.materials.new("H" + m)

    def group(s, name, mirror=False, dens=1., place=(0, 0, 0)):
        """place: where the piece stands in the machine, for the picture a texturing service gets"""
        s.g = {"place": tuple(place), "name": name, "mirror": mirror, "off": Vector((60. * len(s.groups), 0, 0)), "low": bmesh.new(), "dens": dens}; s.g["hid"] = s.g["low"].faces.layers.int.new("hid"); s.groups.append(s.g)

    # ------------------------------------------------ the one way everything is made
    def solid(s, pts, faces, mat, wl=0., wh=.012, hide=(), low=True, high=True, seg=3, soft=None, fold=5.):
        """a closed solid; wl: chamfer in the low mesh, wh: rounding in the high one; hide: faces the low mesh leaves out;
        soft(i, j): this edge of the fine mesh lies on a round and runs through; fold: how many times wh a flat fold (up to 50 degrees) is rounded"""
        pts = [Vector(p) for p in pts]
        def make():
            b = bmesh.new(); L = b.faces.layers.int.new("hid"); v = [b.verts.new(p) for p in pts]
            for i, f in enumerate(faces):
                q = b.faces.new([v[k] for k in f]); q[L] = 1 if i in hide else 0
            bmesh.ops.recalc_face_normals(b, faces=b.faces)
            if b.calc_volume(signed=True) < 0: bmesh.ops.reverse_faces(b, faces=b.faces)
            return b, L
        if low:
            b, L = make()
            if wl: bmesh.ops.bevel(b, geom=[e for e in b.edges if not any(f[L] for f in e.link_faces)], offset=wl, segments=1, affect="EDGES", clamp_overlap=True)
            bmesh.ops.delete(b, geom=[f for f in b.faces if f[L]], context="FACES"); me = bpy.data.meshes.new("t"); b.to_mesh(me); b.free(); s.g["low"].from_mesh(me); bpy.data.meshes.remove(me)
        if high:
            b, L = make(); w = max(wh, wl); b.verts.index_update(); R = b.edges.layers.int.new("round")
            for e in b.edges:
                a_ = math.degrees(e.calc_face_angle(3.)); e[R] = 1 if soft and a_ < 37 and soft(e.verts[0].index, e.verts[1].index) else 2 if fold and 4 < a_ < 50 else 0
            if w:
                q = [e for e in b.edges if e[R] == 2]
                if q: bmesh.ops.bevel(b, geom=q, offset=w * fold, segments=6, profile=.5, affect="EDGES", clamp_overlap=True); q = [e for e in b.edges if e[R] != 1 and len(e.link_faces) == 2 and math.degrees(e.calc_face_angle(3.)) > 30]
                else: q = [e for e in b.edges if e[R] != 1]
                bmesh.ops.bevel(b, geom=q, offset=w, segments=seg, profile=.5, affect="EDGES", clamp_overlap=True)
            for v in b.verts: v.co += s.g["off"]
            for f in b.faces: f.smooth = True
            me = bpy.data.meshes.new("h"); b.to_mesh(me); b.free(); o = bpy.data.objects.new("h", me); bpy.context.scene.collection.objects.link(o); o.modifiers.new("w", "WEIGHTED_NORMAL"); me.materials.append(bpy.data.materials["H" + mat])
            s.n += 1; me.attributes.new("piece", "FLOAT", "FACE").data.foreach_set("value", [((s.n * 37) % 101) / 101] * len(me.polygons)); s.high.append(o)

    def loft(s, rings, mat, cap0=True, cap1=True, **kw):
        """rings of equally many points; cap False: closed, but left out of the low mesh"""
        n = len(rings[0]); pts = [p for r in rings for p in r]; F = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rings) - 1) for k in range(n)]
        h = set(kw.pop("hide", ())) ; F += [tuple(range(n)), tuple((len(rings) - 1) * n + k for k in range(n))]
        if not cap0: h.add(len(F) - 2)
        if not cap1: h.add(len(F) - 1)
        def circle(r):
            r = [Vector(p) for p in r]; c = sum(r, Vector()) / n; d = [(p - c).length for p in r]; return max(d) - min(d) < .04 * max(d)
        if n >= 10 and all(circle(r) for r in rings): kw.setdefault("soft", lambda i, j: i % n == j % n or i // n == j // n)
        s.solid(pts, F, mat, hide=h, **kw)

    def plate(s, fr, poly, h, mat, h0=-.02, taper=0., **kw):
        """a plate with outline poly [(a, b)...] on a frame, from h0 to h; taper draws the top in (same units as a, b)"""
        c = np.mean(poly, 0); top = [((a - c[0]) * (1 - taper / max(1e-6, max(abs(q[0] - c[0]) for q in poly))) + c[0], (b - c[1]) * (1 - taper / max(1e-6, max(abs(q[1] - c[1]) for q in poly))) + c[1]) for a, b in poly]
        s.loft([[fr(a, b, h0) for a, b in poly], [fr(a, b, h) for a, b in top]], mat, cap0=False, **kw)

    def hull(s, pts, mat, mid=None, **kw):
        """the convex body of the points; flat faces stay whole. panel() lays plates on it afterwards"""
        b = bmesh.new(); [b.verts.new(p) for p in pts]; r = bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
        bmesh.ops.dissolve_limit(b, angle_limit=math.radians(2.5), verts=b.verts, edges=b.edges); b.verts.index_update(); P = [v.co.copy() for v in b.verts]; F = [tuple(v.index for v in f.verts) for f in b.faces]; b.free()
        s.mid = sum(P, Vector()) / len(P) if mid is None else Vector(mid); s.solid(P, F, mat, **kw)

    def panel(s, pts, mat, inset=.03, h=.025, clip=(), h0=-.02, bolts=0, bolt_in=.05, out=None, **kw):
        """a plate on the face with these corners, drawn in by inset; clip: (axis vector, low, high) keeps only that part of the face; returns its frame"""
        P = [Vector(p) for p in pts]
        for ax, lo, hi in clip:
            ax = Vector(ax)
            for sg, lim in ((1, lo), (-1, -hi)):
                Q = []
                for i, p in enumerate(P):
                    q = P[(i + 1) % len(P)]; d, e = sg * ax.dot(p) - lim, sg * ax.dot(q) - lim
                    if d >= 0: Q.append(p)
                    if d * e < 0: Q.append(p.lerp(q, d / (d - e)))
                P = Q
        if len(P) < 3: return None
        n = Vector(); c = sum(P, Vector()) / len(P)
        for i, p in enumerate(P): n += (p - c).cross(P[(i + 1) % len(P)] - c)
        n.normalize(); o = Vector(out) if out else c - s.mid
        u = max((P[(i + 1) % len(P)] - P[i] for i in range(len(P))), key=lambda e: e.length).normalized(); fr = Frame(c, u, n.cross(u), o); q = [((p - c).dot(fr.u), (p - c).dot(fr.v)) for p in P]
        if sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))) < 0: q.reverse()
        def shrink(q, d):      # half planes moved in, one after the other
            R = list(q)
            for i in range(len(q)):
                (x0, y0), (x1, y1) = q[i], q[(i + 1) % len(q)]; L = math.hypot(x1 - x0, y1 - y0)
                if L < 1e-6: continue
                nx, ny = -(y1 - y0) / L, (x1 - x0) / L; f = lambda t: (t[0] - x0) * nx + (t[1] - y0) * ny - d; S = []
                for j, t in enumerate(R):
                    w = R[(j + 1) % len(R)]; a, b = f(t), f(w)
                    if a >= 0: S.append(t)
                    if a * b < 0: k = a / (a - b); S.append((t[0] + (w[0] - t[0]) * k, t[1] + (w[1] - t[1]) * k))
                R = S
                if len(R) < 3: return []
            Q = []
            for t in R:
                if not Q or math.hypot(t[0] - Q[-1][0], t[1] - Q[-1][1]) > .004: Q.append(t)
            return Q
        r = shrink(q, inset)
        if len(r) < 3: print("RESULT panel vanished", mat, [tuple(round(v, 2) for v in p) for p in pts]); return None
        s.plate(fr, r, h, mat, h0=h0, **kw)
        if bolts: s.bolts(fr, shrink(q, inset + bolt_in), r=bolts, h=h + bolts * .5)
        return fr

    def skin(s, faces, h, mat, inset=.022, h0=-.02, out=None, **kw):
        """one plate folded over several joined faces (3D outlines that share their corners): even thickness h, drawn in by inset along its rim"""
        V, F = [], []
        for f in faces:
            q = []
            for p in f:
                p = Vector(p); i = next((i for i, v in enumerate(V) if (v - p).length < 2e-3), len(V))
                if i == len(V): V.append(p)
                q.append(i)
            F.append(q)
        Ns = []
        for q in F:
            c = sum((V[i] for i in q), Vector()) / len(q); n = Vector()
            for a, b in zip(q, q[1:] + q[:1]): n += (V[a] - c).cross(V[b] - c)
            if n.dot(Vector(out) if out else c - s.mid) < 0: q.reverse(); n = -n
            Ns.append(n.normalized())
        E = {(a, b): k for k, q in enumerate(F) for a, b in zip(q, q[1:] + q[:1])}; rim = [e for e in E if (e[1], e[0]) not in E]; lo, hi = [], []
        for i, v in enumerate(V):
            G = [np.array(Ns[k]) for k, q in enumerate(F) if i in q]; I = [np.array(Ns[E[e]].cross(V[e[1]] - V[e[0]]).normalized()) for e in rim if i in e]
            off = lambda d: Vector(np.linalg.lstsq(np.array(G + I), np.array([d] * len(G) + [inset] * len(I)), rcond=.12)[0]); lo.append(v + off(h0)); hi.append(v + off(h))
        n = len(V); k = len(F); s.solid(lo + hi, [tuple(i + n for i in q) for q in F] + [tuple(reversed(q)) for q in F] + [(a, b, b + n, a + n) for a, b in rim], mat, hide=range(k, 2 * k), **{"fold": 1.6, **kw})      # a wide rounding would sink a thin plate under the body

    def rect(s, fr, a0, a1, b0, b1, h, mat, cut=0., **kw):
        P = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)] if not cut else [(a0 + cut, b0), (a1 - cut, b0), (a1, b0 + cut), (a1, b1 - cut), (a1 - cut, b1), (a0 + cut, b1), (a0, b1 - cut), (a0, b0 + cut)]
        s.plate(fr, P, h, mat, **kw)

    def box(s, lo, hi, mat, **kw):
        x0, y0, z0 = lo; x1, y1, z1 = hi; s.loft([[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)], mat, **kw)

    def tube(s, a, b, r, mat, n=12, r2=None, turn=0., cap0=True, cap1=True, mid=(), **kw):
        """round piece from a to b; mid: further (t, radius) rings between"""
        a, b = Vector(a), Vector(b); d = (b - a).normalized(); e = d.orthogonal().normalized(); f = d.cross(e); r2 = r if r2 is None else r2
        s.loft([[a.lerp(b, t) + (e * math.cos(2 * math.pi * (k + turn) / n) + f * math.sin(2 * math.pi * (k + turn) / n)) * q for k in range(n)] for t, q in [(0, r), *mid, (1, r2)]], mat, cap0=cap0, cap1=cap1, **kw)

    def bolts(s, fr, places, r=.03, h=.018, mat="steel"):
        for a, b in places: p = fr(a, b, -.01); s.tube(p, fr(a, b, h), r, mat, n=6, r2=r * .9, low=False, wh=r * .16)

    # ------------------------------------------------ bake
    def run(s, size=2048, ext=.05, dist=.11, ao=.35, edge=.018):
        sc = bpy.context.scene; tris = {}; objs = []; [os.remove(s.out + q) for q in ("fremd.npz", "weit.npy") if os.path.exists(s.out + q)]      # another unwrap from here on
        for g in s.groups:
            b = g["low"]; bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
            if g["mirror"]:
                bmesh.ops.bisect_plane(b, geom=list(b.verts) + list(b.edges) + list(b.faces), plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True, dist=1e-5)
            bmesh.ops.triangulate(b, faces=b.faces); b.verts.ensure_lookup_table()
            bad = [f for f in b.faces if f.calc_area() < 1e-7]; bmesh.ops.delete(b, geom=bad, context="FACES")
            for v in b.verts: v.co += g["off"]
            for f in b.faces: f.smooth = True
            me = bpy.data.meshes.new(g["name"]); b.to_mesh(me); b.free(); o = bpy.data.objects.new(g["name"], me); sc.collection.objects.link(o); objs.append(o); tris[g["name"]] = len(me.polygons) * (2 if g["mirror"] else 1)
        print("RESULT triangles", tris)
        bpy.ops.object.select_all(action="DESELECT")
        for o, g in zip(objs, s.groups): o.select_set(True); o.data.attributes.new("grp", "INT", "FACE").data.foreach_set("value", [s.groups.index(g)] * len(o.data.polygons))
        low = objs[0]; bpy.context.view_layer.objects.active = low
        if len(objs) > 1: bpy.ops.object.join()
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(44), island_margin=.003, area_weight=0., correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.select_all(action="SELECT") if False else None
        bpy.ops.uv.seams_from_islands(mark_seams=True, mark_sharp=True); bpy.ops.object.mode_set(mode="OBJECT")
        md = low.modifiers.new("w", "WEIGHTED_NORMAL"); md.keep_sharp = True; bpy.ops.object.modifier_apply(modifier="w")
        # the high pieces become one object, their weighted normals kept: every bake starts far faster
        bpy.ops.object.select_all(action="DESELECT")
        for o in s.high: o.select_set(True)
        bpy.context.view_layer.objects.active = s.high[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); s.high = [bpy.context.view_layer.objects.active]
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0008, area_weight=0., correct_aspect=True); bpy.ops.object.mode_set(mode="OBJECT"); s.high[0].name = "fein"; low.name = "grob"; sc["size"] = size; sc["places"] = [v for g in s.groups for v in g["place"]]
        # cycles on the graphics card if it can
        sc.render.engine = "CYCLES"
        try:
            pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
            for d in pr.devices: d.use = d.type == "OPTIX"
            sc.cycles.device = "GPU"
        except Exception as e: print("RESULT on the processor", e); sc.cycles.device = "CPU"
        sc.render.threads_mode = "FIXED"; sc.render.threads = 6
        bk = sc.render.bake; bk.use_selected_to_active = True; bk.cage_extrusion = ext; bk.max_ray_distance = dist; bk.margin = 10
        m = bpy.data.materials.new("low"); m.use_nodes = True; low.data.materials.clear(); low.data.materials.append(m); tn = m.node_tree.nodes.new("ShaderNodeTexImage"); m.node_tree.nodes.active = tn
        for a in ("visible_diffuse", "visible_glossy", "visible_shadow", "visible_transmission", "visible_volume_scatter"): setattr(low, a, False)

        def mats(kind):
            for name, i in IDS.items():
                h = bpy.data.materials["H" + name]; h.use_nodes = True; nt = h.node_tree; nt.nodes.clear(); N = nt.nodes.new; em = N("ShaderNodeEmission"); nt.links.new(em.outputs[0], N("ShaderNodeOutputMaterial").inputs[0])
                if kind == "id":
                    c = N("ShaderNodeCombineColor"); c.inputs[0].default_value = (i + 1) / 20; at = N("ShaderNodeAttribute"); at.attribute_name = "piece"; nt.links.new(at.outputs["Fac"], c.inputs[1]); nt.links.new(c.outputs[0], em.inputs[0])
                elif kind in ("pos", "nor"): nt.links.new(N("ShaderNodeNewGeometry").outputs["Position" if kind == "pos" else "Normal"], em.inputs[0])
                elif kind == "ao": a = N("ShaderNodeAmbientOcclusion"); a.samples = 8; a.inputs["Distance"].default_value = ao; nt.links.new(a.outputs["AO"], em.inputs[0])
                elif kind == "edge":
                    b = N("ShaderNodeBevel"); b.samples = 8; b.inputs["Radius"].default_value = edge; d = N("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; nt.links.new(b.outputs[0], d.inputs[0]); nt.links.new(N("ShaderNodeNewGeometry").outputs["Normal"], d.inputs[1]); nt.links.new(d.outputs["Value"], em.inputs[0])

        def bake(kind, n):
            im = bpy.data.images.new(kind, size, size, float_buffer=True, is_data=True); tn.image = im; sc.cycles.samples = n; mats("id" if kind == "normal" else kind)
            bpy.ops.object.select_all(action="DESELECT")
            for o in s.high: o.select_set(True)
            low.select_set(True); bpy.context.view_layer.objects.active = low
            bk.margin = 2 if kind == "id" else 10      # a wide margin of ids would run into the neighbour's
            t0 = time.time(); bpy.ops.object.bake(type="NORMAL" if kind == "normal" else "EMIT"); print("RESULT", kind, round(time.time() - t0, 1), "s"); a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(size, size, 4)[..., :3]
        mask = bake("id", 1); D = dict(id=np.rint(mask[..., 0] * 20 - 1).astype(np.int8), piece=mask[..., 1].astype(np.float16), n=bake("normal", 4).astype(np.float16), p=bake("pos", 1), wn=bake("nor", 1).astype(np.float16), ao=bake("ao", 16)[..., 0].astype(np.float16), ed=(1 - bake("edge", 16)[..., 0]).astype(np.float16))
        bpy.ops.wm.save_as_mainfile(filepath=s.out + "szene.blend", compress=True)      # for hoch.py
        D["p"][..., 0] -= np.round(D["p"][..., 0] / 60) * 60; np.savez(s.out + "karten.npz", stripe=np.array([*s.stripe[0], s.stripe[1]]), **D)
        print("RESULT baked", {k: int((D["id"] == v).sum()) for k, v in IDS.items() if (D["id"] == v).any()}, "none", round(float((D["id"] < 0).mean()), 2))
        # the pieces out, a mirrored group with its other half
        me = low.data; me.calc_loop_triangles(); cn = np.array([c.vector[:] for c in me.corner_normals]); uv = np.array([u.uv[:] for u in me.uv_layers.active.data]); co = np.array([v.co[:] for v in me.vertices]); vi = np.array([l.vertex_index for l in me.loops])
        grp = np.array([d.value for d in me.attributes["grp"].data]); T = np.array([t.loops[:] for t in me.loop_triangles]); tg = np.array([grp[t.polygon_index] for t in me.loop_triangles])
        for i, g in enumerate(s.groups):
            L = T[tg == i].ravel(); P = co[vi[L]] - np.array(g["off"]); N_ = cn[L]; U = uv[L] * [1, -1] + [0, 1]
            if g["mirror"]: F = np.array([1, -1, 1.]); P, N_, U = np.r_[P, P * F], np.r_[N_, N_ * F], np.r_[U, U]
            np.savez(s.out + g["name"] + ".npz", p=P, n=N_, uv=U); print("RESULT", g["name"], len(P) // 3, P.min(0).round(2), P.max(0).round(2))


# ---------------------------------------------------------------- paint
def paint(name, out, wear=1., dirt=1., seed=0, black=None, look=None, rim=0., floor=.3, glow=(1., .50, .10)):
    """black: (colour, roughness, metal, wear) of bare worn metal in place of the black paint; look: other LOOK entries; rim: more wear along the edges; floor: smoothest roughness; glow: the lamps' light"""
    LOOK = {**globals()["LOOK"], **(look or {})}
    out = out.rstrip("/") + "/"; z = np.load(out + "karten.npz"); T = ROOT + f"renders/hd-parts/hand-alle/stufe/{name}/"
    I, P, Ao, Ed, Nm, W, Pc = z["id"].astype(int), z["p"].astype(np.float32), z["ao"].astype(np.float32), z["ed"].astype(np.float32), z["n"].astype(np.float32), z["wn"].astype(np.float32), z["piece"].astype(np.float32); s = I.shape[0]
    def noise(f, sd, stretch=(1, 1, 1), oct=4):
        o = 0; am = 1; tot = 0; Q = P * np.array(stretch, np.float32)
        for k in range(oct):
            q = Q * f * 2 ** k + sd * 7.3 + seed; i = np.floor(q); t = q - i; t = t * t * (3 - 2 * t); v = 0
            for c in range(8):
                d = np.array([c & 1, c >> 1 & 1, c >> 2 & 1], np.float32); e = i + d; h = np.sin(e[..., 0].astype(np.float64) * 127.1 + e[..., 1] * 311.7 + e[..., 2] * 74.7 + sd) * 43758.5453; h = (h - np.floor(h)).astype(np.float32); v = v + h * np.prod(np.where(d, t, 1 - t), -1)
            o = o + v * am; tot += am; am *= .55
        return o / tot
    mid = ss(.05, .9, np.abs(P[..., 1])) * .7 + .3; n1, n2, n3 = noise(1.3, 1), noise(6, 2), noise(26, 3); st = noise(9, 4, (1, 1, .10)); side = 1 - np.abs(W[..., 2])
    col = np.zeros((s, s, 3), np.float32); rough = np.full((s, s), .7, np.float32); metal = np.zeros((s, s), np.float32); is_ = lambda *m: np.isin(I, [IDS[k] for k in m])
    for k, (c, r, m) in LOOK.items(): q = I == IDS[k]; col[q] = c; rough[q] = r; metal[q] = m
    if black: q = I == IDS["black"]; col[q] = black[0]; rough[q] = black[1]; metal[q] = black[2]
    fr = os.path.exists(out + "fremd.npz")
    if fr:      # colours of a texturing service (hoch.py): its paint and wear, every piece held to the colour it was given; stripes, lamps and yellow stay ours
        M = np.load(out + "fremd.npz")["base_color"].astype(np.float32); key = I * 200 + np.rint(Pc * 101).astype(int); own = is_("red", "black", "steel", "gun", "rubber"); wear *= .30; dirt *= .75
        ks, inv = np.unique(key[own], return_inverse=True); V = M[own]; seen = Ao[own] > .55; order = np.argsort(inv, kind="stable"); cut = np.searchsorted(inv[order], np.arange(len(ks) + 1)); off = 0; red_ = V[(I[own] == IDS["red"]) & seen]; red_ = np.median(red_, 0) if len(red_) else np.array(LOOK["red"][0])
        for i, kk in enumerate(ks):      # red keeps the service's own shades, moved to our red; a red piece it gave another colour, and all metal, take only its light and dark
            n_ = next(n for n, j in IDS.items() if j == kk // 200); want = np.array(black[0] if black and n_ == "black" else LOOK[n_][0], np.float32); j = order[cut[i]:cut[i + 1]]; v = V[j]; o_ = seen[j]; med = np.median(v[o_] if o_.sum() > 50 else v, 0); far = n_ == "red" and np.abs(med - red_).max() > .15; off += far
            if n_ == "red" and not far: V[j] = v + (want - red_) * .8 + (red_ - med) * .5
            else: L_ = v.mean(-1); V[j] = want * np.clip(L_ / max(.03, med.mean()), .45, 1.5)[:, None] + np.clip(L_ - med.mean() * 1.5, 0, .35)[:, None] * .9
        q = np.clip(V, .01, .95); col[own] = q; g = is_("red"); sat = M.max(-1) - M.min(-1); bare_ = g & (sat < .16) & (M.mean(-1) > .30); metal[bare_] = .55; rough[bare_] = .5; print("RESULT foreign colour,", len(ks), "pieces,", off, "held back")
        y = is_("yellow", "stripe", "lamp"); L_ = M.mean(-1); col[y] *= np.clip(.75 + .45 * L_[y] / max(.05, float(np.median(L_[y]))) if y.any() else 1, .6, 1.12)[..., None] if y.any() else 1
    d = z["stripe"]; q = is_("stripe"); along = P @ d[:3].astype(np.float32) if d[0] else np.arctan2(P[..., 1], P[..., 0]) * d[1] + P[..., 2] * d[2]; dark = q & (along / d[3] % 1 < .5); col[dark] = LOOK["black"][0]
    if fr: col *= (.95 + .10 * n2)[..., None]
    else: col *= (.86 + .20 * n2 + .10 * (Pc - .5) + .10 * (n1 - .5))[..., None]
    def mix(m, c, a=1.): nonlocal col; m = np.clip(m * a, 0, 1)[..., None]; col = col * (1 - m) + np.array(c, np.float32) * m
    edge = ss(.02 / (1 + rim), .14 / (1 + rim), Ed) * ss(.55, .8, Ao); cav = (1 - ss(.35, .9, Ao)); coat = is_("red", "yellow", "stripe", "black", "extra")
    # faded patches, dirt that ran down, dirt in the corners, chips along the edges
    mix(is_("red") * ss(.55, .8, n1), (.71, .24, .21), (.12 if fr else .35) * mid); mix(coat * ss(.58, .75, st) * side, (.16, .075, .05), .40 * dirt * mid); mix((~is_("lamp", "glass")) * ss(.52, .74, n1 * .5 + n2 * .5 + cav * .25), (.17, .105, .07), .38 * dirt * mid)
    mix((~is_("lamp")) * cav, (.040, .030, .027), .85)
    mix(coat * ss(.02, .10, Ed) * ss(.5, .75, Ao) * ss(.35, .5, n2), (.24, .06, .045), .55 * wear)
    chip = coat * edge * ss(.43 - .10 * rim, .52 - .08 * rim, n3 * .45 + n2 * .55); spot = coat * ss(.735, .76, n3 * .5 + n2 * .5); chip = np.clip(chip + spot * .8, 0, 1) * wear; mix(chip, (.46, .44, .42), .9); metal = np.where(chip > .5, .65 + .25 * min(rim, 1), metal); rough = np.where(chip > .5, .5 - .18 * min(rim, 1), rough)
    if black:      # rubbed bright along the edges and in broad patches, scratches, brown where water stands
        g = is_("black") * 1.; rub = g * ss(.50, .72, n1 * .55 + n2 * .45) * (1 - cav); mix(rub, np.array(black[0]) * 1.75, .55 * black[3]); scr = g * ss(.66, .70, noise(5, 9, (1, 1, 14)) * .6 + n3 * .4); mix(scr, (.50, .49, .47), .55 * black[3])
        if rim: br = g * ss(.03, .16, Ed) * ss(.36, .56, n2 * .35 + n3 * .35 + n1 * .3); mix(br, (.72, .695, .68), .95); sheen = g * ss(.42, .80, noise(2.2, 12, (1, 1, .35))); mix(sheen, np.array(black[0]) * 1.5, .24); band = g * ss(.45, .98, np.sin((P @ np.array([.8, .45, 1.5], np.float32)) * 2.1 + n1 * 2.4)) * (.6 + .4 * noise(7, 13, (1, 1, .12))) * (1 - cav); mix(band, np.array(black[0]) * 1.75, .21); rough = np.where(br > .4, floor, rough)
        ed_ = g * ss(.015 / (1 + rim), .09 / (1 + rim), Ed) * ss(.30, .50, n2 * .6 + n3 * .4); mix(ed_, (.56, .55, .53), .85 * black[3]); mix(g * ss(.60, .78, st * .6 + cav * .5), (.20, .11, .07), .5); rough = np.where(g > 0, np.clip(rough - .10 * rub - .08 * ed_, floor, 1), rough); metal = np.where(g > 0, np.clip(metal + .2 * ed_, 0, .95), metal)
    if rim: mix(is_("steel", "gun") * ss(.03, .16, Ed), (.80, .78, .75), .8); mix(coat * (~is_("black")) * ss(.05, .20, Ed) * ss(.42, .56, n2 * .3 + n3 * .4 + n1 * .3), (.62, .60, .58), .92)
    mix(is_("steel", "gun") * edge, (.62, .60, .58), .25 if fr else .55); col *= ((.72 + .28 * ss(.05, .95, Ao)) if fr else (.60 + .40 * ss(.05, .95, Ao)))[..., None]; rough = np.clip(rough + (n2 - .5) * .16 + .15 * cav, floor, 1)
    if os.path.exists(out + "weit.npy"):      # the wide soft shade of the whole machine (weit_ao.py): darker, a little warmer, and no gloss where no sky is seen
        far = np.load(out + "weit.npy"); k_ = s // far.shape[0]; far = ss(.0, .85, np.kron(far, np.ones((k_, k_), np.float32))); lit = is_("lamp", "glass"); far = np.where(lit, 1, far)
        near = ss(.05, .95, Ao); col *= (.82 + .18 * np.where(lit, 1, near))[..., None]; col *= (far[..., None] + (1 - far[..., None]) * np.array([.46, .42, .40], np.float32)); rough = np.clip(rough + .22 * (1 - far), floor, 1); Ao = Ao * (.3 + .7 * far)
    bare = I < 0; col = fill(col, ~bare); Nm = fill(Nm, ~bare); rm = fill(np.stack([ss(0, 1, Ao), rough, metal], -1), ~bare)
    def save(q, n, colour, ext="jpg"):
        o = np.ones((s, s, 4), np.float32); o[..., :3] = np.clip(q, 0, 1); j = bpy.data.images.new(n, s, s); j.colorspace_settings.name = "sRGB" if colour else "Non-Color"; j.pixels.foreach_set(o.ravel()); j.filepath_raw = T + n + "." + ext; j.file_format = "JPEG" if ext == "jpg" else "PNG"; j.save(quality=93)
    save(col, "albedo", True); save(Nm, "normal", False); save(rm, "orm", False)
    if is_("lamp").any(): save(np.where(is_("lamp")[..., None], np.array(glow) * (.75 + .25 * Ao[..., None]), 0), "emission", True, "png")
    r = is_("red"); b = is_("black", "hole", "gun", "rubber") | dark; ok = ~bare; print("RESULT painted", name, "red", round(r[ok].mean(), 2), "dark", round(b[ok].mean(), 2))


def fill(q, ok):
    """empty texels take the mean of their surroundings, near ones first: smaller texture levels then mix no black into the seams"""
    q = np.where(ok[..., None], q, 0).astype(np.float32); L = [(q, ok.astype(np.float32))]
    while L[-1][0].shape[0] > 1:
        c, w = L[-1]; n = c.shape[0] // 2; c2 = (c * w[..., None]).reshape(n, 2, n, 2, -1).sum((1, 3)); w2 = w.reshape(n, 2, n, 2).sum((1, 3)); L.append((c2 / np.maximum(w2, 1e-6)[..., None], (w2 > 0).astype(np.float32)))
    out = L[-1][0]
    for c, w in L[-2::-1]: up = out.repeat(2, 0).repeat(2, 1); out = c * w[..., None] + up * (1 - w[..., None])
    return out


def preview(name, out, groups, png, views, size=620):
    """draws the groups [(npz, [offsets])] with the painted maps; the picture is seen in the game's (left-handed) way"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 32; sc.render.resolution_x = sc.render.resolution_y = size; sc.view_settings.view_transform = "Standard"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"
    except Exception: pass
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (1, 1, 1, 1); b.inputs[1].default_value = .8
    m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; B_ = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); T = ROOT + f"renders/hd-parts/hand-alle/stufe/{name}/"
    def img(n, c): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(T + n + ".jpg"); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"; return t.outputs[0]
    nt.links.new(img("albedo", 1), B_.inputs["Base Color"]); s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(img("orm", 0), s.inputs[0]); nt.links.new(s.outputs[1], B_.inputs["Roughness"]); nt.links.new(s.outputs[2], B_.inputs["Metallic"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(img("normal", 0), nm.inputs["Color"]); nt.links.new(nm.outputs[0], B_.inputs["Normal"]); allp = []
    for g, places in groups:
        q = np.load(out.rstrip("/") + f"/{g}.npz")
        for off in places:
            P = q["p"] + np.array(off); allp.append(P); T3 = P.reshape(-1, 3, 3); fl = (np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]) * q["n"].reshape(-1, 3, 3).mean(1)).sum(1) < 0; ix = np.arange(len(P)).reshape(-1, 3); ix[fl] = ix[fl][:, [0, 2, 1]]
            me = bpy.data.meshes.new("x"); me.from_pydata(P.tolist(), [], ix.tolist()); uv = me.uv_layers.new().data; U = q["uv"][ix.ravel()]; uv.foreach_set("uv", (U * [1, -1] + [0, 1]).ravel()); me.polygons.foreach_set("use_smooth", [True] * len(ix)); me.normals_split_custom_set(q["n"][ix.ravel()].tolist()); me.materials.append(m); o = bpy.data.objects.new("x", me); sc.collection.objects.link(o)
    A = np.concatenate(allp); t = Vector((A.min(0) + A.max(0)) / 2); L = np.linalg.norm(A.max(0) - A.min(0)); l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = 3; l.rotation_euler = [math.radians(v) for v in (40, 15, 60)]; sc.collection.objects.link(l)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = L * .95; R_ = []
    for az, el in views:
        a, e = math.radians(az), math.radians(el); d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))); cam.location = t + d * L * 3; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = png + ".t.png"; bpy.ops.render.render(write_still=True)
        i = bpy.data.images.load(png + ".t.png"); x = np.empty(size * size * 4, np.float32); i.pixels.foreach_get(x); R_.append(x.reshape(size, size, 4)[:, ::-1]); bpy.data.images.remove(i)
    x = np.concatenate(R_, 1); o = bpy.data.images.new("o", x.shape[1], size); o.pixels.foreach_set(x.ravel()); o.filepath_raw = png; o.file_format = "PNG"; o.save(); os.remove(png + ".t.png")
