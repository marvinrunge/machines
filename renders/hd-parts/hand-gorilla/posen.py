"""posen.py -- <out.png> <columns> <tile px> <zoom centre x,y,z or -> <height m> <anim>:<frame>:<az>_<el>...    the machine in frames of its motions, in Blender's quick textured view, as tiles (mirrored like the game shows it)"""
import bpy, sys, json, math, numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]; R = "C:/Projekte/machines/"; ID = "AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7"
m = json.load(open(R + "renders/hd-parts/probe-hand/" + ID + ".json", encoding="utf8")); N = m["rig"]["nodes"]; A = m["rig"]["animations"]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc = bpy.context.scene; mats = {}


def mat(t): return Matrix(((t[0], t[3], t[6], t[9]), (t[1], t[4], t[7], t[10]), (t[2], t[5], t[8], t[11]), (0, 0, 0, 1)))


def material(p):
    f = (p.get("maps") or {}).get("albedo") or p.get("texture") or "-"
    if f not in mats:
        x = mats[f] = bpy.data.materials.new(f[-40:]); x.use_nodes = True; nt = x.node_tree; t = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = t
        if (p.get("maps") or {}).get("albedo"): t.image = bpy.data.images.load(R + "classic/" + f)
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); nt.links.new(t.outputs[0], b.inputs[0])
    return mats[f]


obs = []
for i, n in enumerate(N):
    for p in n["parts"]:
        P = np.array(p["positions"], float).reshape(-1, 3); I = np.array(p["indices"], int)
        if i == 0 or len(I) < 9: continue
        me = bpy.data.meshes.new("p"); me.from_pydata(P[I].tolist(), [], np.arange(len(I)).reshape(-1, 3).tolist())
        if p.get("uvs"): u = np.array(p["uvs"], float).reshape(-1, 2)[I] * [1, -1] + [0, 1]; me.uv_layers.new().data.foreach_set("uv", u.ravel())
        me.materials.append(material(p)); o = bpy.data.objects.new("p", me); sc.collection.objects.link(o); obs.append((i, o))
sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "TEXTURE"; sc.display.shading.show_cavity = False; sc.display.shading.show_shadows = False; sc.display.shading.show_backface_culling = False; sc.view_settings.view_transform = "Standard"
s = int(a[2]); sc.render.resolution_x = sc.render.resolution_y = s; w = bpy.data.worlds.new("w"); sc.world = w; w.color = (1, 1, 1); sc.render.film_transparent = False; sc.display.shading.background_type = "WORLD"
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = float(a[4]); L = a[5:]; c = int(a[1]); r = -(-len(L) // c); O = np.ones((r * s, c * s, 4), np.float32); F = Matrix.Diagonal((1, -1, 1, 1))
for k, q in enumerate(L):
    an, fr, v = q.split(":"); T = [mat(n["transform"]) for n in N]
    if an != "-":
        for t in A[an]["tracks"]: T[t["node"]] = mat(t["samples"][min(int(fr), len(t["samples"]) - 1)])
    Wd = []
    for i, n in enumerate(N): Wd.append(Wd[n["parent"]] @ T[i] if n["parent"] >= 0 else T[i])
    for i, o in obs: o.matrix_world = F @ Wd[i]
    f, _, z = a[3].partition("+"); mid = Vector((0, 0, 7.0)) if f == "-" else (F @ Wd[next(i for i, n in enumerate(N) if n["name"] == f)]).translation + Vector((0, 0, float(z or 0)))      # a node's name follows that node
    az, el = (math.radians(float(x)) for x in v.split("_")); d = Vector((math.cos(az) * math.cos(el), -math.sin(az) * math.cos(el), math.sin(el))); cam.location = mid + d * 60; cam.data.clip_end = 200; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = R + "renders/hd-parts/hand-gorilla/log/pose.png"; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(sc.render.filepath); px = np.empty(s * s * 4, np.float32); i.pixels.foreach_get(px); bpy.data.images.remove(i); y, x = (r - 1 - k // c) * s, k % c * s; O[y:y + s, x:x + s] = px.reshape(s, s, 4)
O[..., 3] = 1; j = bpy.data.images.new("o", c * s, r * s); j.pixels.foreach_set(O.ravel()); j.filepath_raw = a[0]; j.file_format = "PNG"; j.save(); print("RESULT poses", len(L))
