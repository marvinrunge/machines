# Drawing B laid flat onto the original hull shape: each face takes the view it looks towards; tops and undersides keep the original.
import bpy, numpy as np
W="C:/Projekte/machines/renders/hd-parts/commander4/"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="C:/Projekte/machines/renders/hd-parts/ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2/hull/piece.glb")
obs=[o for o in bpy.data.objects if o.type=="MESH"]
allv=np.concatenate([np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in obs]); lo,hi=allv.min(0),allv.max(0); print("RESULT",lo.round(2),hi.round(2),[(o.name,len(o.data.polygons)) for o in obs])
im=bpy.data.images.load(W+"B-gleich.png"); a=np.empty(4*2048*2048,np.float32); im.pixels.foreach_get(a); a=a.reshape(2048,2048,4)[::-1]
def box(r,c):
    m=a[r:r+1024,c:c+1024,:3].min(2)<.8; y=np.where(m.sum(1)>1)[0]; x=np.where(m.sum(0)>1)[0]; return c+x[0],c+x[-1]+1,r+y[0],r+y[-1]+1
mat=bpy.data.materials.new("B"); mat.use_nodes=True; nt=mat.node_tree; t=nt.nodes.new("ShaderNodeTexImage"); t.image=im
p=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"); nt.links.new(t.outputs[0],p.inputs["Base Color"]); p.inputs["Roughness"].default_value=.8
# view: cell, axis across the picture, its direction, the axis looked along, its sign
wide=1 if (hi-lo)[1]>(hi-lo)[0] else 0; deep=1-wide
import sys; sf,ss=[int(x) for x in sys.argv[sys.argv.index("--")+1:][:2]]
V=[(box(0,0),wide,sf,deep,ss),(box(1024,0),wide,-sf,deep,-ss),(box(0,1024),deep,-sf*1,wide,sf),(box(1024,1024),deep,sf*1,wide,-sf)]
for o in obs:
    me=o.data; me.materials.append(mat); k=len(me.materials)-1; uv=me.uv_layers.active.data; M=o.matrix_world; R=M.to_3x3()
    for f in me.polygons:
        n=(R@f.normal).normalized()
        if abs(n[2])>.8: continue
        b,ax,s,_,_=max(V,key=lambda v:n[v[3]]*v[4]); f.material_index=k
        for l in f.loop_indices:
            w=M@me.vertices[me.loops[l].vertex_index].co; u=(w[ax]-lo[ax])/(hi[ax]-lo[ax]); u=u if s>0 else 1-u
            uv[l].uv=((b[0]+u*(b[1]-b[0]))/2048,1-(b[2]+(hi[2]-w[2])/(hi[2]-lo[2])*(b[3]-b[2]))/2048)
bpy.ops.export_scene.gltf(filepath=W+"aufgelegt.glb")
