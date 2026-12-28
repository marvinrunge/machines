import bpy, bmesh, sys
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
o = next(x for x in bpy.data.objects if x.type == "MESH"); o.data.transform(o.matrix_world)
import numpy as np
V=np.array([v.co[:] for v in o.data.vertices])
for x0 in (.95,.9,.85,.8,.75,.7):
    s=V[V[:,0]>x0]; print("RESULT x>",x0,len(s), s.min(0).round(3) if len(s) else '', s.max(0).round(3) if len(s) else '')
# tank: x>0.3
s=V[V[:,0]>.3]; print("RESULT tank",s.min(0).round(3),s.max(0).round(3))
s=V[V[:,0]<-.3]; print("RESULT gun side",s.min(0).round(3),s.max(0).round(3))
