"""Looks at a baked piece: <glb> <texture folder> <out.png> az,el ...   (glb: y up of the exporter is undone by the importer)"""
import bpy, sys, math, os
from mathutils import Vector
f, tex, out, *views = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = 6
sc.render.resolution_x = sc.render.resolution_y = 700; sc.view_settings.view_transform = "Standard"; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (1, 1, 1, 1); b.inputs[1].default_value = .8
bpy.ops.import_scene.gltf(filepath=f); m = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; P = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
def img(n, c):
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(tex, n + ".jpg")); t.image.colorspace_settings.name = "sRGB" if c else "Non-Color"; return t.outputs[0]
nt.links.new(img("albedo", 1), P.inputs["Base Color"]); s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(img("orm", 0), s.inputs[0]); nt.links.new(s.outputs[1], P.inputs["Roughness"]); nt.links.new(s.outputs[2], P.inputs["Metallic"])
n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(img("normal", 0), n.inputs["Color"]); nt.links.new(n.outputs[0], P.inputs["Normal"])
ms = [o for o in sc.objects if o.type == "MESH"]; pts = []
for o in ms: o.data.materials.clear(); o.data.materials.append(m); pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)]); t = (lo + hi) / 2; size = (hi - lo).length
l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = 3; l.rotation_euler = [math.radians(v) for v in (40, 15, 200)]; sc.collection.objects.link(l)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = size * .95; import numpy as np; A = []
for v in views:
    az, el = (math.radians(float(x)) for x in v.split(",")); d = Vector((math.cos(el) * math.sin(az), math.cos(el) * math.cos(az), math.sin(el))); cam.location = t + d * size * 3; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = out + ".t.png"; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(out + ".t.png"); a = np.empty(700 * 700 * 4, np.float32); i.pixels.foreach_get(a); A.append(a.reshape(700, 700, 4)); bpy.data.images.remove(i)
a = np.concatenate(A, 1); o = bpy.data.images.new("o", a.shape[1], 700); o.pixels.foreach_set(a.ravel()); o.filepath_raw = out; o.file_format = "PNG"; o.save(); os.remove(out + ".t.png")
