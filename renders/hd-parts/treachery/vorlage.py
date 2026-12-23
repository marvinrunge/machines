# The original treachery weapon (r_gun) alone as a GLB, the game's x forward turned to -y (front), with its own texture tinted per part.
import bpy, json, sys, os
tex, out = sys.argv[sys.argv.index("--")+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
m=json.load(open("C:/Projekte/machines/classic/models/red/ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_TREACHERY.json"))
n=next(k for k in m["rig"]["nodes"] if k["name"]=="r_gun"); img=bpy.data.images.load(os.path.abspath(tex))
for i,p in enumerate(n["parts"]):
    P=p["positions"]; V=[(P[k+1],-P[k],P[k+2]) for k in range(0,len(P),3)]
    me=bpy.data.meshes.new(f"t{i}"); me.from_pydata(V,[],[(k,k+1,k+2) for k in range(0,len(V),3)])
    if p.get("uvs"):
        uv=me.uv_layers.new().data
        for k in range(len(V)): uv[k].uv=(p["uvs"][2*k],1-p["uvs"][2*k+1])
    ma=bpy.data.materials.new(f"m{i}"); ma.use_nodes=True; t=ma.node_tree; b=next(x for x in t.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value=.8
    d=p["diffuse"]; print("RESULT",i,d,p["emissive"],len(V)//3)
    if p["texture"]:
        im=t.nodes.new("ShaderNodeTexImage"); im.image=img; mx=t.nodes.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.blend_type="MULTIPLY"; mx.inputs[0].default_value=1
        c=[min(1,v*1.6) for v in d[:3]]+[1]; A=[s for s in mx.inputs if s.type=="RGBA"]; t.links.new(im.outputs[0],A[0]); A[1].default_value=c; t.links.new(next(s for s in mx.outputs if s.type=="RGBA"),b.inputs["Base Color"])
    else: b.inputs["Base Color"].default_value=(.02,.02,.02,1)
    if p["emissive"][0]>0: b.inputs["Emission Color"].default_value=(1,.05,.03,1); b.inputs["Emission Strength"].default_value=1
    me.materials.append(ma); o=bpy.data.objects.new(f"t{i}",me); bpy.context.scene.collection.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=out)
