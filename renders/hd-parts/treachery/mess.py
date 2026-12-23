import bpy, numpy as np, math
W="C:/Projekte/machines/renders/hd-parts/treachery/"
for f in ("model","low_poly_glb"):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=W+f"m75/{f}.glb")
    ms=[o for o in bpy.data.objects if o.type=="MESH"]; V=np.concatenate([np.array([o.matrix_world@v.co for v in o.data.vertices]) for o in ms])
    print("RESULT",f,[len(o.data.polygons) for o in ms],V.min(0).round(3),V.max(0).round(3))
    # axis of the muzzle ring, radii by face angle along x
    m=V[(V[:,0]>-.6)&(V[:,0]<-.35)] if f=="model" else V
    if f=="model":
        c=(m[:,1:].min(0)+m[:,1:].max(0))/2; print("RESULT centre y,z",c.round(3)); q=V[:,1:]-c; r=np.hypot(q[:,0],q[:,1]); a=np.degrees(np.arctan2(q[:,1],-q[:,0]))%360
        for x in np.arange(-1,1,.05):
            k=(V[:,0]>=x)&(V[:,0]<x+.05)
            if k.sum()<5: continue
            row=[]
            for s in range(6):
                d=(a-s*60+180)%360-180; kk=k&(abs(d)<4); row.append(f"{r[kk].max():.3f}" if kk.any() else "-")
            cor=[]
            for s in range(6):
                d=(a-s*60-30+180)%360-180; kk=k&(abs(d)<4); cor.append(f"{r[kk].max():.3f}" if kk.any() else "-")
            print("RESULT x",round(x,2),"face",row,"edge",cor,"min",r[k].min().round(3))
