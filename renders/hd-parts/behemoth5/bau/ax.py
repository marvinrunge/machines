import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in ("model.glb","low_poly_glb.glb"):
    bpy.ops.import_scene.gltf(filepath="C:/Projekte/machines/renders/hd-parts/behemoth5/bau/m-rumpf/"+f)
    o=[o for o in bpy.context.selected_objects if o.type=="MESH"][0]; P=np.array([o.matrix_world @ v.co for v in o.data.vertices])
    print("RESULT",f,P.min(0).round(3),P.max(0).round(3))
    # where is the yellow plate / front: lowest-z points' mean
    low=P[P[:,2]<P[:,2].min()+0.05]; print("RESULT low mean",low.mean(0).round(3))
top=P[P[:,2]>P[:,2].max()-0.03]; print("RESULT top mean",top.mean(0).round(3))
for xs in (-0.8,-0.6,-0.3,0.3,0.6,0.8):
    s=P[np.abs(P[:,0]-xs)<0.05]; print("RESULT slice x",xs,"z max",s[:,2].max().round(3),"y span",np.ptp(s[:,1]).round(3))
