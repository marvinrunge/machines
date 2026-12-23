import bpy, sys, numpy as np
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
    for o in bpy.context.scene.objects:
        if o.type!="MESH": continue
        a=np.array([o.matrix_world @ v.co for v in o.data.vertices]); print("RESULT",f.split("/")[-2:],o.name,len(o.data.polygons),a.min(0).round(3),a.max(0).round(3))
