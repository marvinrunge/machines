"""Facts and four turntable pictures of a GLB:  blender -b -P look_glb.py -- <model.glb> <out.png>"""
import bpy, sys, math
from mathutils import Vector
path, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
tris = 0
for o in obs:
    o.data.calc_loop_triangles(); tris += len(o.data.loop_triangles)
pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
print("objects", len(obs), "triangles", tris, "size", tuple(round(x, 3) for x in hi - lo))
for o in obs:
    for m in o.data.materials:
        imgs = [n.image.name + " %dx%d" % tuple(n.image.size) for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image]
        print(" material", m.name, imgs)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 2048, 512
sc.render.film_transparent = False
w = bpy.data.worlds.new("w"); w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1); sc.world = w
centre = (lo + hi) / 2; r = (hi - lo).length / 2
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = r * 2.1 * 4
# four views side by side: turn copies of the model instead of the camera
import copy
for k in range(1, 4):
    for o in obs:
        c = o.copy(); sc.collection.objects.link(c)
        c.rotation_mode = "XYZ"; c.rotation_euler.z += k * math.pi / 2
        c.location.x += k * r * 2.1
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3; sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
cam.location = (centre.x + 1.5 * r * 2.1, centre.y - 10 * r, centre.z); cam.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
