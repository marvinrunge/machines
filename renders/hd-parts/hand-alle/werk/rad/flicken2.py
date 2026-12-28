import numpy as np
def ed(p,L):
    t=open(p,encoding="utf8").read()
    for a,b in L: assert t.count(a)==1,(p,t.count(a),a); t=t.replace(a,b)
    open(p,"w",encoding="utf8",newline="\n").write(t)
W="C:/Projekte/machines/renders/hd-parts/"
ed(W+"rad/rad.py",[
 ('''        for o in H:
            if o["m"] == name: o.data.materials.clear(); o.data.materials.append(m)
''',''),
 ('''full.hide_render = True
''','''full.hide_render = True
# one high object, its weighted normals kept: the bakes start at once instead of after minutes
for o in H: o.data.materials.clear(); o.data.materials.append(bpy.data.materials.get("H" + o["m"]) or bpy.data.materials.new("H" + o["m"]))
bpy.ops.object.select_all(action="DESELECT")
for o in H: o.select_set(True)
bpy.context.view_layer.objects.active = H[0]; bpy.ops.object.convert(target="MESH"); bpy.ops.object.join(); H = [bpy.context.view_layer.objects.active]
''')])
# the nose's lower corner onto the plane of its neighbours
yw=lambda x,z:1.80+.014*x+.64*(2.06-z)
h,e,d=np.array([6,1.94,-1.07]),np.array([3.61,yw(3.61,-1.07),-1.07]),np.array([3.33,3.50,-2.08]); n=np.cross(e-h,d-h); x=(n@h-n[1]*1.77+n[2]*2.08)/n[0]; print("G.x",x)
ed(W+"carrier4/bau/modell.py",[("G=(4.65, 1.77, -2.08)",f"G=({x:.4f}, 1.77, -2.08)"),
 ('''k.tube((x - .10, c, z), (x - .34, c, z), .34, "black", n=10, r2=.12, cap0=False, wh=.02)''','''k.tube((x - .02, c, z), (x - .13, c, z), .62, "hole", n=16, cap0=False, wh=.01); k.tube((x - .10, c, z), (x - .32, c, z), .24, "black", n=8, r2=.10, cap0=False, wh=.02)''')])
