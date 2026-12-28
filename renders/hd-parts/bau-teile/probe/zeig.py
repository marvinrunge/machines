"""quick clay picture of a built piece: zeig.py -- <npz> <out.png> <camera x,y,z> <target x,y,z>  (no paint; a part seen in blue is turned inside out)"""
import bpy, sys, numpy as np
from mathutils import Vector as V
f, out, c, t = sys.argv[sys.argv.index("--") + 1:]; c, t = (V([float(q) for q in s.split(",")]) for s in (c, t)); D = np.load(f); P = D["p"] * [1, -1, 1]; c.y *= -1; t.y *= -1; N = D["n"] * [1, -1, 1]
m = bpy.data.meshes.new("m"); m.from_pydata([tuple(p) for p in P], [], [(i, i + 1, i + 2) for i in range(0, len(P), 3)]); q = P.reshape(-1, 3, 3); g = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); s = (g * N.reshape(-1, 3, 3).mean(1)).sum(1) > 0
print("RESULT", len(q), "triangles, winding along the normals:", round(float(s.mean()), 3)); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc = bpy.context.scene; o = bpy.data.objects.new("m", m); sc.collection.objects.link(o)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); cam.location = c; cam.rotation_euler = (t - c).to_track_quat("-Z", "Y").to_euler(); sc.camera = cam; cam.data.angle = .8
sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.show_cavity = True; sc.display.shading.show_shadows = True; sc.render.resolution_x, sc.render.resolution_y = 1500, 900; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
