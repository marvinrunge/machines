"""A quick look before baking: builds the pieces, draws the fine meshes in plain colours on the rig.  skizze.py -- <out.png> <size> <pose: rest|walk phase> <az,el>...   LOW=1: the game's meshes; NUR=part of node names; ZOOM=x,y,z,width; WAFFEN=0 without weapons"""
import sys, os, math; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/rad", "C:/Projekte/machines/renders/hd-parts/hand-manta"]
import bpy, bmesh, importlib.util, numpy as np
from mathutils import Matrix, Vector
import baukasten as B, gestell as G
D = "C:/Projekte/machines/renders/hd-parts/hand-manta/"; a = sys.argv[sys.argv.index("--") + 1:]; out, size, ph = a[0], int(a[1]), a[2]; LOW = os.environ.get("LOW"); meshes = {}; total = {}
real = B.Kit.__init__
for piece in ("rumpf", "bein", "waffen"):
    s = importlib.util.spec_from_file_location("m_" + piece, D + piece + "/modell.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); k = B.Kit("aggressor-7-manta-skizze", D + "log/skizze/"); k.mid = Vector((0, 0, 0)); m.build(k)
    for i, g in enumerate(k.groups):
        b = g["low"]
        if g["mirror"]: bmesh.ops.bisect_plane(b, geom=list(b.verts) + list(b.edges) + list(b.faces), plane_co=(0, 0, 0), plane_no=(0, 1, 0), clear_inner=True, dist=1e-5)
        bmesh.ops.triangulate(b, faces=b.faces); total[g["name"]] = len(b.faces) * (2 if g["mirror"] else 1); L = []
        if LOW:
            b.verts.index_update(); v = np.array([v.co[:] for v in b.verts]); f = [tuple(q.index for q in p.verts) for p in b.faces]; L = [("gun", v, f, None)] + ([("red", v * [1, -1, 1], [p[::-1] for p in f], None)] if g["mirror"] else [])
        else:
            for o in k.high:
                x = o.data.vertices[0].co.x
                if round(x / 60) == i: v = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", v); L.append((o.data.materials[0].name[1:], v.reshape(-1, 3) - np.array(g["off"]), [tuple(p.vertices) for p in o.data.polygons], None))
        meshes[g["name"]] = L
print("RESULT triangles", total); w = total; print("RESULT whole machine", w["rumpf"] + w["becken"] + 2 * (w["thigh"] + w["shin"] + w["toe"]) + 2 * (w["kanone_fuss"] + w["kanone"] + w["werfer_fuss"] + w["werfer"]) + w["turm"] + w["turm_rohre"] + 30)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 24
try: pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"
except Exception as e: print(e)
mats = {}
for n, (c, r, mt) in B.LOOK.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; q = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); c = tuple(v ** 2.2 for v in c); q.inputs["Base Color"].default_value = (*c, 1); q.inputs["Roughness"].default_value = r; mats[n] = m
    if n == "lamp": q.inputs["Emission Color"].default_value = (1, .3, .04, 1); q.inputs["Emission Strength"].default_value = 3
def place(ph):
    for x in [x for x in bpy.data.objects if x.name.startswith('x')]: bpy.data.objects.remove(x)
    o, _ = G.rest() if ph == "rest" else G.walk(float(ph)) if ph[0] != "t" else G.turn(float(ph[1:]), 1); I = np.eye(3); W = {}
    def put(n, par, R, t): W[n] = (R, t) if par is None else (W[par][0] @ R, W[par][0] @ np.array(t) + W[par][1])
    put("hip", None, *o["hip"]); put("head", "hip", I, G.HEAD); jobs = [("becken", "hip"), ("rumpf", "head")]
    for s in "rl":
        put(s + "_thigh", "hip", *o[s + "_thigh"]); put(s + "_shin", s + "_thigh", *o[s + "_shin"]); put(s + "_toe", s + "_shin", *o[s + "_toe"]); jobs += [("thigh", s + "_thigh"), ("shin", s + "_shin"), ("toe", s + "_toe")]
    for n, t in G.MOUNTS.items(): put(n, "head", I, t)
    put("l1", "auto1", I, (0, 0, G.LIFT["werfer"])); put("l2", "auto2", I, (0, 0, G.LIFT["werfer"])); put("l3", "auto3", I, G.LIFT["turm"])
    if os.environ.get("WAFFEN") != "0": jobs += [(q, n) for n in ("l_gun", "r_gun") for q in ("kanone_fuss", "kanone")] + [("werfer_fuss", "auto1"), ("werfer_fuss", "auto2"), ("werfer", "l1"), ("werfer", "l2"), ("turm", "auto3"), ("turm_rohre", "l3")]
    S = Vector((1, -1, 1)); P = []
    for q, n in jobs:
        if os.environ.get("NUR") and not any(x in n for x in os.environ["NUR"].split(",")): continue
        R, t = W[n]
        for mt, v, f, _ in meshes[q]:
            v = (v @ R.T + t) * [1, -1, 1]; P.append(v); me = bpy.data.meshes.new("x"); me.from_pydata(v.tolist(), [], f); me.materials.append(mats[mt]); ob = bpy.data.objects.new("x", me); sc.collection.objects.link(ob)      # the game's axes are left-handed: y turned over once for all
    return P
P = place(ph)
A = np.concatenate(P); lo, hi = A.min(0), A.max(0); print("RESULT box", lo.round(2), hi.round(2)); c = Vector((lo + hi) / 2); wd = float(np.linalg.norm(hi - lo)) * .80
if os.environ.get("ZOOM"): z = [float(v) for v in os.environ["ZOOM"].split(",")]; c = Vector((z[0], -z[1], z[2])); wd = z[3]
g = bpy.data.meshes.new("g"); g.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)]); gm = bpy.data.materials.new("g"); gm.use_nodes = True; next(x for x in gm.node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.5, .5, .5, 1); g.materials.append(gm); go = bpy.data.objects.new("g", g); sc.collection.objects.link(go); go.is_shadow_catcher = True
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND"); b.inputs[0].default_value = (1, 1, 1, 1); b.inputs[1].default_value = 1.; l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = 3.5; l.rotation_euler = [math.radians(v) for v in (35, 25, 0)]; sc.collection.objects.link(l)
sc.view_settings.view_transform = "Standard"; sc.render.resolution_x = sc.render.resolution_y = size; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = wd; pics = []
for v in a[3:]:
    v = v.split(","); place(v[2] if len(v) > 2 else ph); az, el = (math.radians(float(x)) for x in v[:2]); d = Vector((math.cos(el) * math.cos(az), -math.cos(el) * math.sin(az), math.sin(el))); go.hide_render = el < 0; cam.location = c + d * 40; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = D + "log/t.png"; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(D + "log/t.png", check_existing=False); x = np.empty(size * size * 4, np.float32); i.pixels.foreach_get(x); pics.append(x.reshape(size, size, 4)); bpy.data.images.remove(i)
x = np.concatenate(pics, 1); i = bpy.data.images.new("o", x.shape[1], size); i.pixels.foreach_set(x.ravel()); i.filepath_raw = out; i.file_format = "PNG"; i.save(); print("RESULT picture", out)
