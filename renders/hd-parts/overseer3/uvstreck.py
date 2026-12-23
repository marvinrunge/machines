import bpy,sys,numpy as np
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
    for o in [o for o in bpy.data.objects if o.type=="MESH"]:
        me=o.data; uv=me.uv_layers.active.data; n=0; A=0; bad=[]
        for p in me.polygons:
            P=np.array([o.matrix_world@me.vertices[me.loops[l].vertex_index].co for l in p.loop_indices][:3]); U=np.array([uv[l].uv for l in p.loop_indices][:3])
            e=P[1:]-P[0]; q=np.linalg.qr(e.T)[1].T
            if abs(np.linalg.det(q))<1e-9: continue
            J=np.linalg.solve(q,U[1:]-U[0]); s=np.linalg.svd(J)[1]; r=s[0]/max(s[1],1e-9); A+=p.area
            if r>5: bad.append((round(p.area,4),round(r,1),[round(x,2) for x in p.normal],U.mean(0).round(2).tolist()))
        bad.sort(reverse=True); print("RESULT",f[-22:],o.name,"bad area share",round(sum(b[0] for b in bad)/A,3),bad[:5])
