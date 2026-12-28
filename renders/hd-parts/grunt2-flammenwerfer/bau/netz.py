# The flame thrower's lean mesh from Meshy's own low-poly model: welded, flat areas merged, the funnel (x < -0.55)
# thinned gently and the rest collapsed to the budget; Meshy's lumpy diamond replaced by a flat diamond plate that
# carries the original's flame sign later (zeichen_malen.py). -- <out.glb> <triangles> <funnel triangles>
import bpy, bmesh, sys, math
from mathutils import Vector
out, t, tf = sys.argv[-3], int(sys.argv[-2]), int(sys.argv[-1]); W = "C:/Projekte/machines/renders/hd-parts/grunt2-flammenwerfer/bau/"
FUN = -.55; DY, DZ, H = .234, -.032, .19   # the diamond's centre (y, z) and half diagonal, Meshy's frame
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=W + "m-waffe/low_poly_glb.glb")
o = next(x for x in bpy.data.objects if x.type == "MESH"); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply()
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
inside = lambda c: c.x > .885 and abs(c.y - DY) / H + abs(c.z - DZ) / H < 1.08
# the tank's back face beside the diamond
bvh_src = bm.copy(); from mathutils.bvhtree import BVHTree
gone = [f for f in bm.faces if all(inside(v.co) for v in f.verts)]
bmesh.ops.delete(bm, geom=gone, context="FACES"); print("RESULT diamond faces", len(gone))
tree = BVHTree.FromBMesh(bm); xs = []
for dy, dz in ((H * 1.3, 0), (-H * 1.3, 0), (0, H * 1.3), (0, -H * 1.3)):
    hit = tree.ray_cast(Vector((2, DY + dy, DZ + dz)), Vector((-1, 0, 0)))
    if hit[0]: xs.append(hit[0].x)
X0 = max(xs) if xs else .88; print("RESULT tank back", [round(x, 3) for x in xs])
bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(3), verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces)
n = len(bm.faces); bm.to_mesh(o.data); bm.free(); print("RESULT welded", n)


def collapse(group_test, ratio):
    for g in list(o.vertex_groups): o.vertex_groups.remove(g)
    g = o.vertex_groups.new(name="g"); g.add([v.index for v in o.data.vertices if group_test(v.co)], 1, "ADD")
    d = o.modifiers.new("d", "DECIMATE"); d.ratio = ratio; d.vertex_group = "g"; d.vertex_group_factor = 1
    bpy.ops.object.modifier_apply(modifier="d")


fun = lambda: sum(1 for p in o.data.polygons if all(o.data.vertices[i].co.x <= FUN for i in p.vertices))
nf = fun(); collapse(lambda c: c.x <= FUN, (len(o.data.polygons) - (nf - tf)) / len(o.data.polygons)); nf2 = fun()
collapse(lambda c: c.x > FUN, (t - 10) / len(o.data.polygons))
print("RESULT funnel", nf, "->", nf2, "all", len(o.data.polygons))
bm = bmesh.new(); bm.from_mesh(o.data)
# the diamond plate: front at X0 + 0.05, a slanted rim down to X0 - 0.02 (inside the tank's face)
X1 = X0 + .055; pts = [(DY + H, DZ), (DY, DZ + H), (DY - H, DZ), (DY, DZ - H)]
F = [bm.verts.new((X1, y, z)) for y, z in pts]; Bk = [bm.verts.new((X0 - .14, DY + (y - DY) * 1.02, DZ + (z - DZ) * 1.02)) for y, z in pts]
f = bm.faces.new(F); f.normal_update()
if f.normal.x < 0: f.normal_flip()
for i in range(4):
    j = (i + 1) % 4; s = bm.faces.new([F[i], Bk[i], Bk[j], F[j]]); s.normal_update(); c = s.calc_center_median()
    if s.normal.dot(Vector((0, c.y - DY, c.z - DZ))) < 0: s.normal_flip()
bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
print("RESULT plate front x", round(X1, 3), "triangles", len(o.data.polygons))
bpy.ops.object.shade_smooth_by_angle(angle=.6); bpy.ops.export_scene.gltf(filepath=out)
