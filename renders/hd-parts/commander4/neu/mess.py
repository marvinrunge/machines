import bpy,sys,numpy as np,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
o=next(x for x in bpy.data.objects if x.type=="MESH"); m=o.data; m.transform(o.matrix_world)
t=BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices for p in m.polygons])
def d(x,z,s=-1):
    h=t.ray_cast(Vector((x,s*3,z)),Vector((0,-s,0)))[0]; return None if h is None else round(h.y,3)
print("RESULT front across z=.56", [(round(x,2),d(x,.56)) for x in np.arange(0,.68,.02)])
print("RESULT front across z=-.495", [(round(x,2),d(x,-.495)) for x in np.arange(0,.68,.02)])
print("RESULT front down x=.245", [(round(z,2),d(.245,z)) for z in np.arange(-.95,.96,.03)])
print("RESULT front gap x=0", [(round(z,2),d(0.003,z)) for z in np.arange(-.95,.96,.06)])
for z0 in (.56,.037,-.495): # octagon corner extents along rays from the centre
    print("RESULT octa", z0, [(a, next((round(r,3) for r in np.arange(.2,.3,.005) if (d(.245+r*math.cos(math.radians(a)),z0+r*math.sin(math.radians(a))) or 9) > -.55),None)) for a in range(0,360,45)], [d(.245+.225*math.cos(math.radians(a)),z0+.225*math.sin(math.radians(a))) for a in range(0,360,45)])
