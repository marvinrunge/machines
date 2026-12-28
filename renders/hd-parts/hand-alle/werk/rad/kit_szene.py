p="C:/Projekte/machines/renders/hd-parts/rad/baukasten.py"; s=open(p).read()
a='s.high = [bpy.context.view_layer.objects.active]\n'
assert s.count(a)==1
s=s.replace(a,a+'''        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0008, area_weight=0., correct_aspect=True); bpy.ops.object.mode_set(mode="OBJECT"); s.high[0].name = "fein"; low.name = "grob"; sc["size"] = size\n''')
a='        D["p"][..., 0] -= np.round'
assert s.count(a)==1
s=s.replace(a,'        bpy.ops.wm.save_as_mainfile(filepath=s.out + "szene.blend", compress=True)      # for hoch.py\n'+a)
open(p,"w").write(s)
