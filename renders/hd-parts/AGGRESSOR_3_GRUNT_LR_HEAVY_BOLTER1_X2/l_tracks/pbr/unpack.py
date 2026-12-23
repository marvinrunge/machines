import bpy,sys,os
src,out=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
for o in bpy.data.objects: print(o.name,o.type,len(o.data.polygons) if o.type=="MESH" else "")
for m in bpy.data.materials:
    for n in m.node_tree.nodes:
        if n.type=="TEX_IMAGE": print("tex",n.image.name,n.image.size[:],[ (l.to_node.type,l.to_socket.name) for o in n.outputs for l in o.links]); n.image.save_render(os.path.join(out,n.image.name.replace("/","_")+".png")) if False else (setattr(n.image,"filepath_raw",os.path.join(out,"t-"+n.image.name.split(".")[0].replace("/","_")+".png")),setattr(n.image,"file_format","PNG"),n.image.save())
o=next(o for o in bpy.data.objects if o.type=="MESH"); uv=o.data.uv_layers.active.data
for i in range(6): print([round(v,3) for v in o.matrix_world@o.data.vertices[o.data.loops[i].vertex_index].co],[round(v,4) for v in uv[i].uv])
