import bpy, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
W="C:/Projekte/machines/renders/hd-parts/treachery/"
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=W+"m75/low_poly_glb.glb"); o=next(x for x in bpy.data.objects if x.type=="MESH"); o.data.transform(o.matrix_world)
t=BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
def y(x,z):
    h=t.ray_cast(Vector((x,-2,z)),Vector((0,1,0)))[0]; return f"{-h.y:.3f}" if h else "-"
for x in (.02,.165,.27,.4,.6,.75,.82): print("RESULT z-profile x",x,[(round(z,2),y(x,z)) for z in np.arange(-.32,.321,.02)])
for z in (0,.1,.15,.25,-.225,.225,.19): print("RESULT x-profile z",z,[(round(x,2),y(x,z)) for x in np.arange(-.62,.9,.04)])
for a in (0,15,30): 
    d=Vector((0,-math.cos(math.radians(a)),math.sin(math.radians(a))))
    print("RESULT inner r at angle",a,[(round(x,2),round((t.ray_cast(Vector((x,0,0))+d*.2,d)[0] or Vector((x,0,0))).yz.length,3)) for x in np.arange(-.58,-.1,.06)])
for a in (0,30): print("RESULT floor x by r, angle",a,[(round(r,2),round((t.ray_cast(Vector((-2,-math.cos(math.radians(a))*r,math.sin(math.radians(a))*r)),Vector((1,0,0)))[0] or Vector((9,0,0))).x,3)) for r in np.arange(.02,.7,.02)])
