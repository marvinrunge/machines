"""Large views of a GLB (side and three-quarter), soft light on grey, to judge ribs and edges.
    blender -b --factory-startup --python-exit-code 1 -P big_views.py -- <model.glb> <out prefix> [px]"""
import math, sys
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
path, prefix = args[0], args[1]
px = int(args[2]) if len(args) > 2 else 1200
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
c, r = (lo + hi) / 2, (hi - lo).length / 2
sc = bpy.context.scene
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = px, int(px * 0.75)
sc.view_settings.view_transform = "Standard"
w = bpy.data.worlds.new("w"); w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (0.55, 0.55, 0.55, 1); bg.inputs[1].default_value = 1.0
sc.world = w
for rot, e in (((math.radians(50), 0, math.radians(30)), 3.0), ((math.radians(120), 0, math.radians(-150)), 1.5)):
    s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.data.energy = e
    s.rotation_euler = rot; sc.collection.objects.link(s)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 2.3 * r
# Views named by the direction the camera looks from: side (+y), three-quarter (front-left, above), front (+x).
for name, d in (("side", Vector((0, 1, 0))), ("quarter", Vector((1, 1, 0.6)).normalized()), ("front", Vector((1, 0, 0)))):
    cam.location = c + d * 4 * r
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{prefix}-{name}.png"
    bpy.ops.render.render(write_still=True)
    print("written", sc.render.filepath)
