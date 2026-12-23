"""looks at the fine and the low mesh of a piece without baking: blender -b -P schau.py -- <piece> <group> <out.png> <az> <el> [high|low] [x y z size]"""
import sys, math, runpy, bpy
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); import baukasten as B
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; piece, grp, out, az, el = A[0], A[1], A[2], float(A[3]), float(A[4]); what = A[5] if len(A) > 5 else "high"; at_ = [float(v) for v in A[6:10]] if len(A) > 9 else None


def run(s, size=0, **kw):
    g = next(g for g in s.groups if g["name"] == grp); off = g["off"]; sc = bpy.context.scene
    if what == "low":
        for o in s.high: o.hide_render = True
        me = bpy.data.meshes.new("low"); g["low"].to_mesh(me); o = bpy.data.objects.new("low", me); o.location = off; sc.collection.objects.link(o); O = [o]
    else: O = [o for o in s.high if (sum((v.co for v in o.data.vertices[:4]), Vector()) / 4 - off).length < 30]; [setattr(o, "hide_render", o not in O) for o in s.high]
    col = {"red": (.6, .12, .08), "black": (.12, .12, .13), "steel": (.5, .5, .5), "yellow": (.8, .55, .1), "hole": (0, 0, 0), "stripe": (.9, .8, .1), "lamp": (1, .5, .1), "gun": (.25, .25, .27)}
    for m in bpy.data.materials: m.diffuse_color = (*col.get(m.name[1:], (.5, .5, .5)), 1)
    P = [o.matrix_world @ Vector(c) for o in O for c in o.bound_box]; lo = Vector([min(p[i] for p in P) for i in range(3)]); hi = Vector([max(p[i] for p in P) for i in range(3)]); c = (lo + hi) / 2; S = (hi - lo).length
    if at_: c = off + Vector(at_[:3]); S = at_[3]
    a, e = math.radians(az), math.radians(el); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = S; cam.clip_end = 1000; q = bpy.data.objects.new("c", cam); q.location = c + d * 50; q.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(q); sc.camera = q
    sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.color_type = "MATERIAL"; sc.display.shading.light = "STUDIO"; sc.display.shading.show_cavity = True; sc.render.resolution_x = sc.render.resolution_y = 1000; sc.render.filepath = out; bpy.ops.render.render(write_still=True)


B.Kit.run = run; sys.argv = ["x", "--", "8"]; runpy.run_path("C:/Projekte/machines/renders/hd-parts/hand-ballista/" + piece + "/modell.py", run_name="__main__")
