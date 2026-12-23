"""The painted cannon with its turning part ("spin") turned by an angle about the barrels' axis, as the game turns the
gun node when it fires: to see that nothing of it runs into the fixed housing.
    blender -b --python-exit-code 1 -P spin_test.py -- <painted.glb> <out.glb> <degrees>"""
import math, sys
import bpy
from mathutils import Matrix
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
YC, ZC = 1.509, 3.711  # the axis, build_gun.py's centre of the old cannon
spin = bpy.data.objects["spin"]
m = Matrix.Translation((0, YC, ZC)) @ Matrix.Rotation(math.radians(float(a[2])), 4, "X") @ Matrix.Translation((0, -YC, -ZC))
spin.matrix_world = m @ spin.matrix_world
for o in bpy.context.scene.objects:
    o.select_set(o.type == "MESH")
bpy.ops.export_scene.gltf(filepath=a[1], export_format="GLB", use_selection=True)
