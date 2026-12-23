# One outer side plate of the left track, with its picture, as a GLB for Tripo's PBR maps.
import bpy, json, sys, numpy as np
src, tex, out = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
part = next(n for n in json.load(open(src))["rig"]["nodes"] if n["name"]=="l_trs")["parts"][0]
P=np.array(part["positions"]).reshape(-1,3,3); U=np.array(part["uvs"]).reshape(-1,3,2)
keep=P[:,:,1].mean(1)>(P[:,:,1].max()+P[:,:,1].min())/2; P,U=P[keep],U[keep]
n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])[:,1]; f=n<0; P[f]=P[f][:,::-1]; U[f]=U[f][:,::-1]
verts,idx=np.unique(np.round(P.reshape(-1,3),4),axis=0,return_inverse=True); idx=idx.reshape(-1,3)
m=bpy.data.meshes.new("plate"); m.from_pydata(verts.tolist(),[],idx.tolist())
uv=m.uv_layers.new(name="UVMap"); u=U.reshape(-1,2).copy(); u[:,1]=1-u[:,1]; uv.data.foreach_set("uv",u.ravel())
o=bpy.data.objects.new("plate",m); bpy.context.scene.collection.objects.link(o)
mat=bpy.data.materials.new("plate"); mat.use_nodes=True; t=mat.node_tree; s=next(x for x in t.nodes if x.type=="BSDF_PRINCIPLED")
i=t.nodes.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(tex); t.links.new(i.outputs["Color"],s.inputs["Base Color"]); m.materials.append(mat)
bpy.ops.export_scene.gltf(filepath=out,export_format="GLB"); print("plate",len(idx),"triangles")
