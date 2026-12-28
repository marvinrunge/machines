"""The launcher's two tubes made hollow (skill: barrels round, hollow, with depth): werfer.npz -> werfer-rohre.npz. Each tube is cut
out of the flat front plate with a boolean, a bore 0.9 m deep with a closed back, walls and back in a near-black patch of the
launcher's own paint; the plate's baked corner normals are kept.   blender -b -P rohre.py"""
import bpy, bmesh, math, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/ballista4/bau/"
Y, Z, RAD, DEPTH, FRONT = 1.0, 1.8, .40, .9, 1.08
z = np.load(W + "werfer.npz"); P, Nn, U = z["p"], z["n"], z["uv"]
bpy.ops.wm.read_factory_settings(use_empty=True)
key = {}; vi = np.array([key.setdefault(tuple(v), len(key)) for v in P.round(5)])
verts = [None] * len(key)
for v, i in key.items(): verts[i] = v
me = bpy.data.meshes.new("w"); me.from_pydata(verts, [], [tuple(vi[k:k + 3]) for k in range(0, len(vi), 3)]); me.validate()
uvl = me.uv_layers.new(name="UV")
for poly in me.polygons:
    for l in poly.loop_indices: pass
# from_pydata keeps faces in order and each face's loops in the given order
for f, poly in enumerate(me.polygons):
    for j, l in enumerate(poly.loop_indices): uvl.data[l].uv = (U[3 * f + j][0], 1 - U[3 * f + j][1])
store = {}
for k in range(len(P)): store[(tuple(P[k].round(4)), tuple(np.round(Nn[k], 2)))] = Nn[k]
ob = bpy.data.objects.new("w", me); bpy.context.collection.objects.link(ob)
mat = bpy.data.materials.new("plate"); me.materials.append(mat)
# the cutters
cm = bpy.data.materials.new("bore")
for s in (1, -1):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=RAD, radius2=RAD, depth=2.0)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=__import__("mathutils").Matrix.Rotation(math.pi / 2, 3, "Y"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(FRONT - DEPTH + 1.0, s * Y, Z))
    m2 = bpy.data.meshes.new("c"); bm.to_mesh(m2); m2.uv_layers.new(name="UV"); m2.materials.append(cm)
    c = bpy.data.objects.new("c", m2); bpy.context.collection.objects.link(c)
    b = ob.modifiers.new("b", "BOOLEAN"); b.operation = "DIFFERENCE"; b.solver = "EXACT"; b.object = c; b.use_hole_tolerant = True; b.material_mode = "TRANSFER"
    bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier="b"); c.hide_render = True; bpy.data.objects.remove(c)
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
z2 = np.load(W + "werfer-karten.npz"); c = z2["c"]; S = c.shape[0]; lum = c @ [.3, .59, .11]; sat = c.max(2) - c.min(2)
ok = ((lum < .09) & (sat < .06) & (np.abs(z2["p"]).sum(2) > 0)).astype(float); k = 24; cs = ok.cumsum(0).cumsum(1)
win = cs[k:, k:] - cs[:-k, k:] - cs[k:, :-k] + cs[:-k, :-k]; win[:40] = win[-40:] = 0; win[:, :40] = win[:, -40:] = 0; y, x = np.unravel_index(win.argmax(), win.shape); print("RESULT black patch", x, y, win.max() / k / k)
u0, v0, du = (x + 3) / S, (y + 3) / S, (k - 6) / S
me.calc_loop_triangles(); uvl = me.uv_layers["UV"].data; V, N2, UV = [], [], []; nb = 0
for t in me.loop_triangles:
    poly = me.polygons[t.polygon_index]; cen = np.array(poly.center); rc = math.hypot(cen[1] - math.copysign(Y, cen[1]), cen[2] - Z)
    bore = cen[0] < FRONT - .03 and rc < RAD + .02  # by place, not by material: the boolean does not keep the cutter's material on every face
    for l in t.loops:
        co = np.array(me.vertices[me.loops[l].vertex_index].co); V.append(co)
        if bore:
            r = np.array([0, co[1] - math.copysign(Y, co[1]), co[2] - Z]); d = np.linalg.norm(r)
            n = -r / d if poly.normal[0] < .9 and d > RAD * .8 else np.array([1., 0, 0])   # walls look in, the back looks out of the bore
            N2.append(n); a = math.atan2(r[2], r[1]) if d > 1e-6 else 0
            UV.append((u0 + du * (a / math.pi + 1) / 2, 1 - (v0 + du * min((FRONT - co[0]) / DEPTH, 1))))  # karten rows run bottom-up, the npz v top-down
        else:
            n = store.get((tuple(co.round(4)), tuple(np.round(np.array(poly.normal), 2))))
            if n is None:  # a corner on the hole's rim, or a moved one: the nearest stored corner of the same facing, else the face's own
                n = np.array(poly.normal)
            N2.append(n); u = uvl[l].uv; UV.append((u[0], 1 - u[1]))
    nb += bore
V, N2, UV = np.array(V), np.array(N2, float), np.array(UV)
print("RESULT triangles", len(V) // 3, "bore", nb, "box", V.min(0).round(2), V.max(0).round(2))
np.savez(W + "werfer-rohre.npz", p=V, n=N2, uv=UV)
