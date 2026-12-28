import bpy,sys
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
    for o in bpy.data.objects:
        if o.type=="MESH": print("RESULT",f[-30:],o.name,len(o.data.polygons),[round(v,2) for v in o.dimensions],[tuple(i.size) for i in bpy.data.images])
