import bpy, numpy as np
from mathutils import Matrix
W="C:/Projekte/machines/renders/hd-parts/behemoth4/bau/m-rumpf/"
front=np.array([[0,-1,0],[-1,0,0],[0,0,1.]])
for f in ("model.glb","low_poly_glb.glb"):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=W+f)
    o=[o for o in bpy.context.selected_objects if o.type=="MESH"][0]; m=o.matrix_world.copy(); o.data.transform(m)
    a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",a); h=a.reshape(-1,3)@front.T
    print("RESULT",f,len(o.data.polygons),"min",h.min(0).round(3),"max",h.max(0).round(3))
    lo,hi=h.min(0),h.max(0)
    # slices along z: x extent and y extent
    for z in np.linspace(lo[2],hi[2],12):
        s=h[np.abs(h[:,2]-z)<(hi[2]-lo[2])/30]
        if len(s): print("RESULT z %.3f x %.3f..%.3f y %.3f..%.3f"%(z,s[:,0].min(),s[:,0].max(),s[:,1].min(),s[:,1].max()))
    fr=h[h[:,0]>hi[0]-.06]; print("RESULT front-most y", np.percentile(fr[:,1],[0,25,50,75,100]).round(3), "z",fr[:,2].min().round(3),fr[:,2].max().round(3))
