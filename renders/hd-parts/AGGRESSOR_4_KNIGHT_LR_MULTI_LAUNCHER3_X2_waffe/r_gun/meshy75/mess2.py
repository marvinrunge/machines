import bpy, numpy as np, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
o=[x for x in bpy.data.objects if x.type=='MESH'][0]; o.data.transform(o.matrix_world)
T=BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices for p in o.data.polygons])
def ray(a,d,k):
    r=T.ray_cast(Vector(a),Vector(d)); return '  .  ' if r[0] is None else '%5d'%round(r[0][k]*1000)
print('  x   top(y.1) top(y.3) bot(y.1) | side+ z.3 z0 z-.25 z-.45 | side- z.3 z-.45')
for x in np.arange(-.95,.96,.02): print('%5d '%round(x*1000),*[ray((x,y,2),(0,0,-1),2) for y in(.1,.3,.42)],ray((x,.1,-2),(0,0,1),2),ray((x,.3,-2),(0,0,1),2),'|',*[ray((x,2,z),(0,-1,0),1) for z in(.3,0,-.25,-.45)],'|',*[ray((x,-2,z),(0,1,0),1) for z in(.3,-.45)])
print('front depth, rows z, cols y')
ys=np.arange(-.45,.46,.03); print('     ',*['%5d'%round(y*1000) for y in ys])
for z in np.arange(.6,-.61,-.04): print('%5d'%round(z*1000),*[ray((-2,y,z),(1,0,0),0) for y in ys])
print('rib ends: side+ along z at rib columns')
for z in np.arange(.55,-.56,-.03): print('%5d'%round(z*1000),*[ray((x,2,z),(0,-1,0),1) for x in(-.455,-.285,-.115,.055,.22,-.37)])
print('top ribs across y'); 
for y in np.arange(-.45,.46,.05): print('%5d'%round(y*1000),*[ray((x,y,2),(0,0,-1),2) for x in(-.41,-.22,-.02,.17,-.3,-.8,.5)])
print('back, rows z'); ys=np.arange(-.45,.46,.05); print('     ',*['%5d'%round(y*1000) for y in ys])
for z in np.arange(.68,-.7,-.05): print('%5d'%round(z*1000),*[ray((2,y,z),(-1,0,0),0) for y in ys])
