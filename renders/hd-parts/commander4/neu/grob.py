import bpy,bmesh,sys,math
a,b,t,ang=sys.argv[sys.argv.index("--")+1:]; t=int(t)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a)
o=next(x for x in bpy.data.objects if x.type=="MESH"); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5); n0=len(bm.faces)
bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(float(ang)),verts=bm.verts,edges=bm.edges); bmesh.ops.triangulate(bm,faces=bm.faces,quad_method="BEAUTY",ngon_method="BEAUTY")
n1=len(bm.faces); bm.to_mesh(o.data); bm.free()
if n1>t:
    m=o.modifiers.new("d","DECIMATE"); m.ratio=t/n1; m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier="d")
bpy.ops.object.shade_smooth_by_angle(angle=.6); print("RESULT",n0,n1,len(o.data.polygons)); bpy.ops.export_scene.gltf(filepath=b)
