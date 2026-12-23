"""What Tripo painted, back into the frame of piece.glb: undoes to_tripo.py's turn and centring, splits the mesh by
material into one object each (named after the material without "gun_": fix, spin) and writes a plain GLB (no
Meshopt, which fit_gun.py's reader cannot read).
    blender -b --python-exit-code 1 -P from_tripo.py -- <tripo.glb> <offset.json> <out.glb>"""
import json, math, sys
import bpy
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
off = Vector(json.load(open(a[1]))["centre"])
m = Matrix.Translation(off) @ Matrix.Rotation(math.radians(90), 4, "Z")
for o in bpy.context.scene.objects:
    o.select_set(False)
for o in obs:
    o.matrix_world = m @ o.matrix_world
    o.select_set(True)
bpy.context.view_layer.objects.active = obs[0]
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
if len(obs) > 1:
    bpy.ops.object.join()
ob = bpy.context.view_layer.objects.active
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.separate(type="MATERIAL")
bpy.ops.object.mode_set(mode="OBJECT")
for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
    mats = [s.material.name for s in o.material_slots if s.material and len(o.data.polygons)]
    used = {o.material_slots[p.material_index].material.name for p in o.data.polygons}
    name = next(iter(used)) if used else "empty"
    o.name = o.data.name = name.replace("gun_", "")
    print(o.name, len(o.data.polygons), "triangles", sorted(used))
for o in bpy.context.scene.objects:
    o.select_set(o.type == "MESH")
bpy.ops.export_scene.gltf(filepath=a[2], export_format="GLB", use_selection=True, export_apply=True)
print("wrote", a[2])
