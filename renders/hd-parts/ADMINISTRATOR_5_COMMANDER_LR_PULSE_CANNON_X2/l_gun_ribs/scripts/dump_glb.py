"""Prints each mesh object of a GLB: bounding box, triangle count, and its distinct corner positions (rounded) with
the materials; for studying an old piece before rebuilding it.
    blender -b --factory-startup --python-exit-code 1 -P dump_glb.py -- <model.glb> [object substring]"""
import sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=args[0])
want = args[1] if len(args) > 1 else ""
for o in sorted((o for o in bpy.context.scene.objects if o.type == "MESH"), key=lambda o: o.name):
    o.data.calc_loop_triangles()
    co = np.array([o.matrix_world @ v.co for v in o.data.vertices])
    print(f"== {o.name}: {len(o.data.loop_triangles)} tris, lo {np.round(co.min(0), 3)}, hi {np.round(co.max(0), 3)}")
    if want and want not in o.name:
        continue
    pts = sorted({tuple(np.round(p, 3)) for p in co})
    print(f"   {len(pts)} distinct corners")
    for p in pts:
        print("  ", p)
