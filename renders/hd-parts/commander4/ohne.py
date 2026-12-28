import bpy,bmesh
W="C:/Projekte/machines/renders/hd-parts/commander4/"
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=W+"auf11.glb")
o=bpy.data.objects["body"]; bm=bmesh.new(); bm.from_mesh(o.data); M=o.matrix_world
key=lambda v:tuple(round(c,3) for c in v.co); par={}
def f(a):
    par.setdefault(a,a)
    while par[a]!=a: a=par[a]
    return a
for q in bm.faces:
    k=[key(v) for v in q.verts]
    for x in k[1:]: par[f(x)]=f(k[0])
top={}
for q in bm.faces:
    r=f(key(q.verts[0])); top[r]=max(top.get(r,-9),max((M@v.co).z for v in q.verts))
print("RESULT",{str(k):round(v,2) for k,v in top.items()})
bmesh.ops.delete(bm,geom=[q for q in bm.faces if top[f(key(q.verts[0]))]>5],context="FACES"); bm.to_mesh(o.data)
bpy.ops.export_scene.gltf(filepath=W+"vorlage.glb")
