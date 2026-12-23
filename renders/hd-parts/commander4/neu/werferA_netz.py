# Launcher A's lean mesh: the shell from Meshy's low-poly model (one half reduced and mirrored), the six tubes built
# clean on its measures. -- <out.glb> <triangles of the shell>
import bpy, bmesh, sys, math
out, t = sys.argv[-2], int(sys.argv[-1]); W = "C:/Projekte/machines/renders/hd-parts/commander4/neu/"
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=W + "werferA75/low_poly_glb.glb")
o = next(x for x in bpy.data.objects if x.type == "MESH"); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.transform_apply()
bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-5)
hole = lambda c: abs(c.x) < .497 and -.747 < c.z < .812 and -.76 < c.y < -.34
bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(hole(v.co) for v in f.verts)], context="FACES")
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=1e-4)
# loose leftovers of the tubes
seen = set(); drop = []
for f in list(bm.faces):
    if f in seen: continue
    st, g = [f], []; seen.add(f)
    while st:
        q = st.pop(); g.append(q)
        for e in q.edges:
            for h in e.link_faces:
                if h not in seen: seen.add(h); st.append(h)
    if len(g) < 60: drop += g
print("RESULT leftovers", len(drop), "of", len(bm.faces)); bmesh.ops.delete(bm, geom=drop, context="FACES")
bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(4), verts=bm.verts, edges=bm.edges); bmesh.ops.triangulate(bm, faces=bm.faces); n = len(bm.faces)
bm.to_mesh(o.data); bm.free()
g = o.vertex_groups.new(name="mitte"); g.add([v.index for v in o.data.vertices if abs(v.co.x) > .002], 1, "ADD")
d = o.modifiers.new("d", "DECIMATE"); d.ratio = t / 2 / n; d.vertex_group = "mitte"; d.vertex_group_factor = .2; bpy.ops.object.modifier_apply(modifier="d")
bm = bmesh.new(); bm.from_mesh(o.data)
for v in bm.verts:
    if abs(v.co.x) < .004: v.co.x = 0
q = bmesh.ops.duplicate(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:])["geom"]; fs = [f for f in q if isinstance(f, bmesh.types.BMFace)]
for v in q:
    if isinstance(v, bmesh.types.BMVert): v.co.x *= -1
bmesh.ops.reverse_faces(bm, faces=fs); bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if v.co.x == 0], dist=1e-4); bmesh.ops.triangulate(bm, faces=bm.faces); print("RESULT shell", len(bm.faces))


def fan(pts, front=True):  # a flat polygon facing -y
    V = [bm.verts.new(p) for p in pts]; f = bm.faces.new(V); f.normal_update()
    if f.normal.y > 0: f.normal_flip()


F0 = -.356; fan([(x, F0, z) for x, z in ((.54, .72), (.38, .9), (-.38, .9), (-.54, .72), (-.54, -.7), (-.42, -.8), (.42, -.8), (.54, -.7))])
N = 12; a, c = .2435, .139
for cx in (-.245, .245):
    for cz in (.56, .037, -.495):
        oc = [(a, c), (c, a), (-c, a), (-a, c), (-a, -c), (-c, -a), (c, -a), (a, -c)]
        ring = lambda r, y: [bm.verts.new((cx + r * math.cos(2 * math.pi * (i + .5) / N), y, cz + r * math.sin(2 * math.pi * (i + .5) / N))) for i in range(N)]
        B = [bm.verts.new((cx + x, F0, cz + z)) for x, z in oc]; T = [bm.verts.new((cx + x, -.708, cz + z)) for x, z in oc]
        for i in range(8):
            j = (i + 1) % 8
            if (i == 7 and cx < 0) or (i == 3 and cx > 0): continue  # the flat on the neighbour's
            bm.faces.new([B[i], B[j], T[j], T[i]])
        R = [ring(.19, -.708), ring(.152, -.743), ring(.132, -.725), ring(.132, -.37)]
        e = [bm.edges.new((L[i], L[(i + 1) % len(L)])) if not bm.edges.get((L[i], L[(i + 1) % len(L)])) else bm.edges.get((L[i], L[(i + 1) % len(L)])) for L in (T, R[0]) for i in range(len(L))]
        bmesh.ops.triangle_fill(bm, edges=e, use_beauty=True, normal=(0, -1, 0))
        for p, q in ((R[0], R[1]), (R[1], R[3])):
            for i in range(N): bm.faces.new([p[i], p[(i + 1) % N], q[(i + 1) % N], q[i]])
        bm.faces.new(R[3])
        for v in R[2]: bm.verts.remove(v)
        # facings: away from the tube's own body
        own = {f for v in B + T + R[0] + R[1] + R[3] for f in v.link_faces}
        for f in own:
            f.normal_update(); m = f.calc_center_median(); r = math.hypot(m.x - cx, m.z - cz); out_ = ((m.x - cx) * f.normal.x + (m.z - cz) * f.normal.z)
            wrong = f.normal.y > 0 if abs(f.normal.y) > .5 else (out_ > 0 if r < .15 else out_ < 0)
            if wrong: f.normal_flip()
bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(o.data); print("RESULT triangles", len(o.data.polygons))
bpy.ops.object.shade_smooth_by_angle(angle=.5); bpy.ops.export_scene.gltf(filepath=out)
