# blender -b -P render_angle.py -- <glb> <out prefix> az,el [az,el ...]: the model from those directions, 1920x1080, white.
import bpy, sys, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
f, pre, views = a[0], a[1], a[2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x, sc.render.resolution_y = 2048, 2048
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .7
try: sc.view_settings.view_transform = "Standard"
except TypeError: pass
bpy.ops.import_scene.gltf(filepath=f)
ms = [o for o in sc.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in ms for c in o.bound_box]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
t = (lo + hi) / 2; size = (hi - lo).length
l = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); l.data.energy = 1.2
l.rotation_euler = [math.radians(v) for v in (45, 15, 35)]; sc.collection.objects.link(l)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = size * .42
for v in views:
    az, el = (math.radians(float(x)) for x in v.split(","))
    d = Vector((math.cos(el) * math.sin(az), -math.cos(el) * math.cos(az), math.sin(el)))
    cam.location = t + Vector((0,0,.03*size)) + d * size * 3
    cam.rotation_euler = (t + Vector((0,0,.03*size)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{pre}-{v.replace(',', '_')}.png"; bpy.ops.render.render(write_still=True)
print("DONE")
