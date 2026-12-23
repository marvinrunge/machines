import bpy, numpy as np, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
o=[x for x in bpy.data.objects if x.type=='MESH'][0]; o.data.transform(o.matrix_world)
V=np.array([v.co for v in o.data.vertices]); T=BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices for p in o.data.polygons])
print('box',V.min(0).round(3),V.max(0).round(3))
for y in np.arange(V[:,1].min(),V[:,1].max(),.04):   # body silhouettes by rays from outside, along the length
    f=lambda a,b:(lambda r:None if r[0] is None else round(r[0][2] if b[2] else r[0][0],3))(T.ray_cast(Vector(a),Vector(b)))
    print('y%.2f'%y,'x+-',f((2,y,.05),(-1,0,0)),f((-2,y,.05),(1,0,0)),'z+-',f((.05,y,2),(0,0,-1)),f((.05,y,-2),(0,0,1)))
s=V[:,1].min()-1; sgn=1
for z in np.arange(-.36,.37,.02): print('%.2f '%z+' '.join('  . ' if (r:=T.ray_cast(Vector((x,s,z)),Vector((0,1,0))))[0] is None else '%4d'%round(r[3]*1000-1000) for x in np.arange(-.26,.27,.02)))
