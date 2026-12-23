import bpy,bmesh,numpy as np
W="C:/Projekte/machines/renders/hd-parts/commander4/"
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=W+"t25/rumpf/model.glb")
for o in [o for o in bpy.data.objects if o.type=="MESH"]:
    me=o.data; print("RESULT",o.name,len(me.polygons),[m.name for m in me.materials],[ (i.name,tuple(i.size)) for i in bpy.data.images]); M=o.matrix_world
    V=np.array([M@v.co for v in me.vertices]); par=list(range(len(V)))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    d={}
    for i,p in enumerate(V.round(4)): par[f(i)]=f(d.setdefault(tuple(p),i))
    for q in me.polygons:
        for v in q.vertices[1:]: par[f(v)]=f(q.vertices[0])
    g={}
    for q in me.polygons: g.setdefault(f(q.vertices[0]),[]).append(q.index)
    for r,fs in sorted(g.items(),key=lambda t:-len(t[1])):
        P=V[[v for k in fs for v in me.polygons[k].vertices]]; print("RESULT  ",len(fs),P.min(0).round(3),P.max(0).round(3))
    # does anything in the texture serve two places?
    uv=np.array([l.uv for l in me.uv_layers.active.data]); N=1024; hit=np.zeros((N,N),np.int16); own=np.zeros((N,N)); both=0
    for q in me.polygons:
        t=uv[list(q.loop_indices)]*N; x0,y0=np.floor(t.min(0)).astype(int); x1,y1=np.ceil(t.max(0)).astype(int)
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); a,b,c=t[:3]; D=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(D)<1e-6: continue
        u=((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/D; v=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/D; m=(u>.02)&(v>.02)&(u+v<.98)
        ys,xs=(Y[m]-.5).astype(int)%N,(X[m]-.5).astype(int)%N; hit[ys,xs]+=1
    print("RESULT used",(hit>0).mean().round(3),"twice",(hit>1).mean().round(4))
