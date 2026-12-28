import bpy, json, numpy as np
m=json.load(open("C:/Projekte/machines/classic/remake/models/red/ADMINISTRATOR_2_BOSS_T_BEE_BOMB.json")); N={n["name"]:n for n in m["rig"]["nodes"]}
bpy.ops.wm.read_factory_settings(use_empty=True); V=[]
for p in N["recoil"]["parts"]:
    a=np.array(p["positions"]).reshape(-1,3); print("PART",p["texture"],p.get("uvs") is not None,len(a)//3)
    V=[(x,-y,z) for x,y,z in a]; me=bpy.data.meshes.new("k"); me.from_pydata(V,[],[(i,i+1,i+2) for i in range(0,len(V),3)]); o=bpy.data.objects.new("k",me); bpy.context.scene.collection.objects.link(o)
    mt=bpy.data.materials.new("m"); mt.use_nodes=True; q=next(x for x in mt.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value=(1,.5,.1,1) if "star" in p["texture"] else (.35,.35,.38,1); me.materials.append(mt)
for q in ("hip","body","gun","recoil"): print("AT",q,np.round(N[q]["transform"],3).tolist())
bpy.ops.export_scene.gltf(filepath="C:/Projekte/machines/renders/hd-parts/boss2/klammer.glb")
