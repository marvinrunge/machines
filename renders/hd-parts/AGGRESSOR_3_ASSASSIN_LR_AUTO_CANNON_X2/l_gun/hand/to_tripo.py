"""Turns a piece (front along +x) so its front faces Tripo's front (glTF +Z = Blender -y) and centres it on the
origin; or, with --back, undoes that on what Tripo returns. The offset is kept in <glb>.json.
    blender -b --python-exit-code 1 -P to_tripo.py -- <in.glb> <out.glb> [--back <offset.json>]"""
import json, math, sys
import bpy
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
turn = Matrix.Rotation(math.radians(-90), 4, "Z")
if "--back" in a:
    off = Vector(json.load(open(a[a.index("--back") + 1]))["centre"])
    m = Matrix.Translation(off) @ turn.inverted()
else:
    pts = [o.matrix_world @ v.co for o in obs for v in o.data.vertices]
    off = Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])
    m = turn @ Matrix.Translation(-off)
    json.dump({"centre": list(off)}, open(a[1] + ".json", "w"))
for o in obs:
    o.matrix_world = m @ o.matrix_world
    o.select_set(True)
bpy.context.view_layer.objects.active = obs[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
bpy.ops.export_scene.gltf(filepath=a[1], export_format="GLB", use_selection=True)
print("wrote", a[1], "centre", [round(x, 3) for x in off])
