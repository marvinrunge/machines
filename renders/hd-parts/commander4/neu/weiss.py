# low-poly mesh in plain grey with flat shading and its edges darkened, to judge the shape
import bpy,sys
a,b=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a)
for o in list(bpy.data.objects):
    if o.type!="MESH": continue
    m=bpy.data.materials.new("g"); m.use_nodes=True; p=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value=(.3,.3,.32,1); p.inputs["Roughness"].default_value=.9
    k=bpy.data.materials.new("k"); k.use_nodes=True; q=next(n for n in k.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value=(0,0,0,1)
    o.data.materials.clear(); o.data.materials.append(m); o.data.materials.append(k)
    w=o.modifiers.new("w","WIREFRAME"); w.thickness=max(o.dimensions)*.0015; w.use_replace=False; w.material_offset=1
bpy.ops.export_scene.gltf(filepath=b,export_apply=True)
