import bpy,sys,bmesh
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f)
    for o in bpy.data.objects:
        if o.type=="MESH":
            bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm,faces=bm.faces); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); n=len(bm.faces); seen=set(); c=[]
            for g in bm.faces:
                if g in seen: continue
                st=[g]; seen.add(g); k=0
                while st:
                    q=st.pop(); k+=1
                    for e in q.edges:
                        for h in e.link_faces:
                            if h not in seen: seen.add(h); st.append(h)
                c.append(k)
            print("RESULT",f[-40:],o.name,n,[round(x,2) for x in o.dimensions],sorted(c)[::-1][:12],[m.name for m in o.data.materials],[(i.name,i.size[0]) for i in bpy.data.images])
