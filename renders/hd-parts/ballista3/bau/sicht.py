# blender -b -P sicht.py -- <out.png> <npz> <texture folder> [<npz> <folder> ...] -- az,el ...: textured pieces from several sides, one sheet
import bpy, sys, math, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; k = a.index("--"); out, items, views = a[0], a[1:k], a[k + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x = sc.render.resolution_y = 700
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .5
try: sc.view_settings.view_transform = "Standard"
except TypeError: pass
pts = []
for f, tex in zip(items[::2], items[1::2]):
    z = np.load(f); P, U, K = z["p"].copy(), z["uv"].copy(), z["n"].copy(); n = len(P) // 3
    t = P.reshape(-1, 3, 3); g = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); bad = (g * K.reshape(-1, 3, 3).mean(1)).sum(1) < 0
    for A in (P, U, K): B = A.reshape(n, 3, -1); B[bad] = B[bad][:, [0, 2, 1]]
    me = bpy.data.meshes.new("m"); me.from_pydata([tuple(p) for p in P], [], [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(n)])
    uv = me.uv_layers.new(); uv.data.foreach_set("uv", np.c_[U[:, 0], 1 - U[:, 1]].astype(np.float32).ravel())
    me.normals_split_custom_set_from_vertices([tuple(x) for x in z["n"]]) if False else None
    me.shade_smooth()
    try: me.normals_split_custom_set([tuple(x) for x in K])
    except Exception as e: print(e)
    o = bpy.data.objects.new("o", me); sc.collection.objects.link(o); pts += [Vector(p) for p in P[::7]]
    m = bpy.data.materials.new("t"); m.use_nodes = True; nt = m.node_tree; b = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    def img(name, col):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(tex + "/" + name + ".jpg")
        if not col: t.image.colorspace_settings.name = "Non-Color"
        return t
    nt.links.new(img("albedo", 1).outputs[0], b.inputs["Base Color"]); orm = img("orm", 0); sp = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(orm.outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], b.inputs["Roughness"]); nt.links.new(sp.outputs[2], b.inputs["Metallic"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(img("normal", 0).outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    me.materials.append(m)
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)]); t = (lo + hi) / 2; size = (hi - lo).length
for rot, e in (((45, 15, 35), 2.5), ((-60, 0, 200), 1.0)):
    l = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); l.data.energy = e; l.rotation_euler = [math.radians(v) for v in rot]; sc.collection.objects.link(l)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = size * 1.05
shots = []
for v in views:  # az measured from the front (+x), as in the Studio
    az, el = (math.radians(float(x)) for x in v.split(","))
    d = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))); cam.location = t + d * size * 3
    cam.rotation_euler = (t - cam.location).to_track_quat("-Z", "Y").to_euler()
    f = out + f".{len(shots)}.png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True); shots.append(f)
ims = []
for f in shots:
    i = bpy.data.images.load(f); q = np.empty(700 * 700 * 4, np.float32); i.pixels.foreach_get(q); ims.append(q.reshape(700, 700, 4))
sheet = np.concatenate(ims, 1); j = bpy.data.images.new("s", sheet.shape[1], 700); j.pixels.foreach_set(sheet.ravel()); j.filepath_raw = out; j.file_format = "PNG"; j.save()
import os
for f in shots: os.remove(f)
