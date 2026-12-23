# The new Commander 4 hull (rumpf-klein.glb: Meshy 7.5, 2700 triangles) in the original's space, front +x, yellow side
# -y: cut into hip / body / head, closed at the cuts, with solid antenna blades. -> teile.glb, parts named as the rig.
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector
P = "C:/Projekte/machines/renders/hd-parts/commander4/"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=P + "auf11.glb")
V, ant = [], []
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    for f in o.data.polygons:
        t = [o.matrix_world @ o.data.vertices[i].co for i in f.vertices]
        if max(v.z for v in t) > 6: ant.append([v.copy() for v in t])
        else: V += [tuple(v) for v in t]
V = np.array(V); lo, hi = V.min(0), V.max(0); print("RESULT original", lo.round(3), hi.round(3), "antennas", len(ant))
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=P + "neu/rumpf-klein.glb"); src = next(o for o in bpy.data.objects if o.type == "MESH"); mat = src.data.materials[0]
bm = bmesh.new(); bm.from_mesh(src.data); bm.transform(Matrix(((0, -1, 0, 0), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) @ src.matrix_world)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
A = np.array([v.co for v in bm.verts]); l2, h2 = A.min(0), A.max(0); s = (hi - lo) / (h2 - l2); print("RESULT stretch", s.round(3))
bm.transform(Matrix.Translation(Vector(lo)) @ Matrix.Diagonal((*s, 1)) @ Matrix.Translation(-Vector(l2)))
print("RESULT open edges", sum(e.is_boundary for e in bm.edges))
Z = np.array([v.co for v in bm.verts])
for z in np.arange(2.7, 4.8, .06):
    q = Z[abs(Z[:, 2] - z) < .05]
    if len(q): print("RESULT z %.2f" % z, len(q), "x", q[:, 0].min().round(2), q[:, 0].max().round(2), "y", q[:, 1].min().round(2), q[:, 1].max().round(2))
ZHIP, ZHEAD = 2.935, 4.425
uvn = bm.loops.layers.uv.active.name
im = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and any(k.to_socket.name == "Base Color" for k in n.outputs[0].links)).image
w, h = im.size; px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[..., :3]


def patch(want):  # an even patch of one paint on a big face
    lay = bm.loops.layers.uv.active; best = None
    for f in bm.faces:
        t = np.array([l[lay].uv[:] for l in f.loops][:3]); e1, e2 = (t[1] - t[0]) * w, (t[2] - t[0]) * w
        if abs(e1[0] * e2[1] - e1[1] * e2[0]) < 3000: continue
        c = np.random.default_rng(1).dirichlet((2, 2, 2), 80) @ t; q = px[np.clip((c[:, 1] * h).astype(int), 0, h - 1), np.clip((c[:, 0] * w).astype(int), 0, w - 1)]
        e = abs(q - want).mean() + q.std(0).mean() * 2
        if best is None or e < best[0]: best = (e, t)
    print("RESULT patch", round(float(best[0]), 3)); return best[1]


yel, red, blk = patch(np.array([.88, .58, .16])), patch(np.array([.78, .15, .1])), patch(np.array([.08, .08, .09]))


def piece(z0, z1):
    q = bm.copy(); lay = q.loops.layers.uv.active
    for z, no in ((z0, (0, 0, -1)), (z1, (0, 0, 1))):
        if z is None: continue
        g = q.verts[:] + q.edges[:] + q.faces[:]
        cut = bmesh.ops.bisect_plane(q, geom=g, plane_co=(0, 0, z), plane_no=no, clear_outer=True, dist=1e-5)["geom_cut"]
        if no[2] < 0: continue  # an underside standing on the next part is never seen
        ed = [x for x in cut if isinstance(x, bmesh.types.BMEdge) and x.is_boundary]
        fs = [f for f in bmesh.ops.triangle_fill(q, edges=ed, use_beauty=True, normal=no)["geom"] if isinstance(f, bmesh.types.BMFace)]
        for f in fs:
            for l, u in zip(f.loops, blk.mean(0) + (blk - blk.mean(0)) * .3): l[lay].uv = u
        print("RESULT cap", z, len(ed), len(fs))
    return q


parts = {"hip": piece(None, ZHIP), "body": piece(ZHIP, ZHEAD), "head": piece(ZHEAD, None)}
L = parts["body"]; lay = L.loops.layers.uv.active
for t in ant:  # the original's flat triangles get a ridge on both faces
    base, mid, tip = sorted(t, key=lambda v: v.z); n = (mid - base).cross(tip - base).normalized(); top0 = base.lerp(tip, .34).lerp(mid, .45)
    uv = yel if base.y < 0 else red; ce = uv.mean(0); uv = ce + (uv - ce) * .6; ring = [(base, uv[0]), (mid, uv[1]), (tip, uv[2])]
    for s_ in (1, -1):
        for i in range(3):
            tri = [ring[i], ring[(i + 1) % 3], (top0 + n * .05 * s_, ce)][::s_]
            F = L.faces.new([L.verts.new(q[0]) for q in tri])
            for lp, q in zip(F.loops, tri): lp[lay].uv = q[1]
            F.normal_update()
bpy.data.objects.remove(src)
for name, q in parts.items():
    bmesh.ops.triangulate(q, faces=q.faces); m = bpy.data.meshes.new(name); q.to_mesh(m); m.materials.append(mat)
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); m.shade_smooth(); m.set_sharp_from_angle(angle=.6)
    C = np.array([v.co for v in m.vertices]); print("RESULT", name, len(m.polygons), C.min(0).round(2), C.max(0).round(2))
bpy.ops.export_scene.gltf(filepath=P + "neu/teile.glb", export_apply=True, export_image_format="JPEG", export_jpeg_quality=92)
