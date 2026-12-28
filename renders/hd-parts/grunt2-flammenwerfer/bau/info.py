import bpy,sys
f=sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
for o in bpy.data.objects:
    if o.type=="MESH":
        import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.triangulate(bm,faces=bm.faces)
        xs=[v.co for v in bm.verts]; print("RESULT",o.name,len(bm.faces),[round(min(c[i] for c in xs),3) for i in range(3)],[round(max(c[i] for c in xs),3) for i in range(3)])
        # loose parts
        bm.verts.ensure_lookup_table(); seen=set(); parts=[]
        for v in bm.verts:
            if v in seen: continue
            st=[v]; seen.add(v); n=0
            while st:
                q=st.pop(); n+=1
                for e in q.link_edges:
                    w=e.other_vert(q)
                    if w not in seen: seen.add(w); st.append(w)
            parts.append(n)
        print("RESULT loose",len(parts),sorted(parts)[-8:])
