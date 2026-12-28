import bpy,bmesh,sys,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
o=next(x for x in bpy.data.objects if x.type=="MESH"); bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5)
seen=set()
for f in bm.faces:
    if f.index in seen: continue
    st=[f]; g=[]; seen.add(f.index)
    while st:
        q=st.pop(); g.append(q)
        for e in q.edges:
            for h in e.link_faces:
                if h.index not in seen: seen.add(h.index); st.append(h)
    V=np.array([v.co for q in g for v in q.verts]); print("RESULT",len(g),V.min(0).round(3),V.max(0).round(3))
