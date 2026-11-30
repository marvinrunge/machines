"""A Tripo GLB stretched per axis (Blender axes, before the fit), saved as fixed.glb beside it for meshy_rig.py:
    blender -b -P stretch_glb.py -- <model.glb> <sx> <sy> <sz>"""
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]
path, s = a[0], [float(x) for x in a[1:4]]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
    o.data.transform(__import__("mathutils").Matrix.Diagonal((*s, 1)) @ o.matrix_world)
    o.matrix_world.identity()
    o.data.update()
bpy.ops.export_scene.gltf(filepath=os.path.join(os.path.dirname(path), "fixed.glb"), export_format="GLB")
print("stretched", s)
