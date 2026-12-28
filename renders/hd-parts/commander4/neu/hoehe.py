import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W="C:/Projekte/machines/renders/hd-parts/commander4/neu/"
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=W+"werfer75c/model.glb")
o=next(x for x in bpy.data.objects if x.type=="MESH"); o.data.transform(o.matrix_world); o.matrix_world.identity()
n=len(o.data.vertices); V=np.empty(n*3,np.float32); o.data.vertices.foreach_get("co",V); V=V.reshape(-1,3); lo,hi=V.min(0),V.max(0); print("RESULT box",lo.round(3),hi.round(3))
o.data.calc_loop_triangles(); T=np.empty(len(o.data.loop_triangles)*3,np.int32); o.data.loop_triangles.foreach_get("vertices",T)
t=BVHTree.FromPolygons(V.tolist(),T.reshape(-1,3).tolist()); N=500; H={}
for name,ax,s,u,v in (("rechts",0,1,1,2),("links",0,-1,1,2),("dach",2,1,0,1),("boden",2,-1,0,1),("vorn",1,-1,0,2),("hinten",1,1,0,2)):
    A=np.full((N,N),np.nan,np.float32); D=Vector((0,0,0)); D[ax]=-s
    for i in range(N):
        for j in range(N):
            p=Vector((0,0,0)); p[u]=lo[u]+(j+.5)/N*(hi[u]-lo[u]); p[v]=lo[v]+(i+.5)/N*(hi[v]-lo[v]); p[ax]=(hi if s>0 else lo)[ax]+s*.01
            h=t.ray_cast(p,D,.6)
            if h[0]: A[i,j]=((hi[ax]-h[0][ax]) if s>0 else (h[0][ax]-lo[ax]))
    H[name]=A
np.savez(W+"hoehe.npz",lo=lo,hi=hi,**H)
R=[np.nan_to_num(np.clip(1-H[k]/.09,0,1),nan=1) for k in H]
P=np.concatenate([np.concatenate(R[:3],1),np.concatenate(R[3:],1)][::-1]); im=bpy.data.images.new("h",P.shape[1],P.shape[0]); im.pixels.foreach_set(np.stack([P,P,P,np.ones_like(P)],-1).astype(np.float32).ravel()); im.filepath_raw=W+"hoehe.png"; im.file_format="PNG"; im.save()
