"""The Knights' multi launcher as a clean coarse mesh on the measures of its Meshy 7.5 model (user 2026-12-21), since
collapsing that model tears its tubes: box in rings, ribs, four fins, six round tubes with real depth. Bake the fine
model onto it with reduce_piece.py (<coarse.glb>), then blacken the bores with --bores.
    blender -b --factory-startup -P launcher_built.py -- <fine.glb> <coarse.glb>
    blender -b --factory-startup -P launcher_built.py -- --bores <baked.glb> <out.glb>"""
import bpy, bmesh, math, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
FRONT, BORE, N, RO, RI, CY, CZ = -.949, -.55, 10, .118, .088, .205, (.42, .01, -.41)


def load(path):
    bpy.ops.import_scene.gltf(filepath=path)
    o = next(x for x in bpy.data.objects if x.type == "MESH")
    o.data.transform(o.matrix_world); o.matrix_world.identity()
    return o


def save(o, path):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_image_format="JPEG", export_jpeg_quality=92)


if a[0] == "--bores":
    o = load(a[1]); me = o.data; uv = me.uv_layers.active.data
    kinds = {}
    for n in me.materials[0].node_tree.nodes:
        if n.type == "TEX_IMAGE" and n.image:
            to = [l.to_node.type for l in n.outputs["Color"].links]
            kinds["n" if "NORMAL_MAP" in to else "c" if "BSDF_PRINCIPLED" in to else "o"] = n.image
    maps = {k: np.array(i.pixels[:], np.float32).reshape(i.size[1], i.size[0], 4) for k, i in kinds.items()}
    me.calc_loop_triangles(); count = 0
    for t in me.loop_triangles:
        P = np.array([me.vertices[v].co for v in t.vertices])
        # a bore's triangle runs from the rim to the apex, which stands on a tube's axis
        if not (abs(P[:, 0].max() - BORE) < .02 and P[:, 0].min() < FRONT + .02): continue
        if abs(abs(P[P[:, 0].argmax(), 1]) - CY) > .03: continue
        count += 1
        for k, m in maps.items():
            h, w = m.shape[:2]
            T = np.array([[uv[l].uv[0] * w - .5, uv[l].uv[1] * h - .5] for l in t.loops])
            lo = np.maximum(np.floor(T.min(0)).astype(int) - 4, 0); hi = np.minimum(np.ceil(T.max(0)).astype(int) + 5, [w, h])
            X, Y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
            (ax, ay), (bx, by), (cx, cy) = T
            d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
            if abs(d) < 1e-9: continue
            u = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / d; v = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / d
            s = 2 / math.sqrt(abs(d)); on = (u > -s) & (v > -s) & (1 - u - v > -s)
            depth = np.clip((u * P[0, 0] + v * P[1, 0] + (1 - u - v) * P[2, 0] - FRONT) / .1, 0, 1)
            grey = .10 * (1 - depth) + .008
            box = m[lo[1]:hi[1], lo[0]:hi[0]]
            box[on, :3] = np.repeat(grey[on][:, None], 3, 1) if k == "c" else (1, .95, 0) if k == "o" else (.5, .5, 1)
    for k, i in kinds.items():
        i.pixels[:] = maps[k].ravel(); i.update(); i.pack()
    print("RESULT bores", count, "triangles,", len(me.loop_triangles), "in all, maps", sorted(kinds)); save(o, a[2]); sys.exit()

fine = load(a[0])
tree = BVHTree.FromPolygons([v.co for v in fine.data.vertices], [p.vertices for p in fine.data.polygons])
# the tubes' middles from the fine model: where a ray from the front meets a tube's rim or runs into its bore
hits = np.array([(y, z) for y in np.arange(-.36, .361, .01) for z in np.arange(-.58, .581, .01)
                 if (r := tree.ray_cast(Vector((-2, y, z)), Vector((1, 0, 0))))[0] and (r[0][0] < -.94 or r[0][0] > 0)])
tubes = []
for sy in (-CY, CY):
    for sz in CZ:
        h = hits[(np.abs(hits[:, 0] - sy) < .16) & (np.abs(hits[:, 1] - sz) < .16)]
        tubes.append((h.max(0) + h.min(0)) / 2); print("RESULT tube", tubes[-1].round(3), "size", (h.max(0) - h.min(0)).round(3))
bm = bmesh.new()


def V(*p):
    return bm.verts.new(p)


def face(vs, out):
    f = bm.faces.new(vs); f.normal_update()
    if f.normal.dot(Vector(out)) < 0: f.normal_flip()
    return f


def ring(x, w, h, c):
    return [V(x, y, z) for y, z in ((w, h - c), (w - c, h), (c - w, h), (-w, h - c), (-w, c - h), (c - w, -h), (w - c, -h), (w, c - h))]


RINGS = [(-.913, .372, .592, .01), (-.934, .39, .612, .03), (-.89, .444, .668, .045), (-.60, .429, .645, .045), (-.56, .392, .633, .04),
         (.385, .325, .535, .03), (.40, .338, .541, .03), (.515, .337, .529, .03), (.545, .29, .50, .03), (.575, .27, .462, .01)]
rings = [ring(*r) for r in RINGS]
for k, (p, q) in enumerate(zip(rings, rings[1:])):
    for i in range(8):
        j = (i + 1) % 8; vs = [p[i], p[j], q[j], q[i]]
        m = sum((v.co for v in vs), Vector()) / 4
        face(vs, (0, -m.y, -m.z) if k == 0 else (0, m.y, m.z))
face(rings[-1], (1, 0, 0))


def circle(c, r, x):
    return [V(x, c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in (2 * math.pi * (i + .5) / N for i in range(N))]


edges = [bm.edges.get((rings[0][i], rings[0][(i + 1) % 8])) for i in range(8)]
for c in tubes:
    base, lip, bore, end = circle(c, RO, -.913), circle(c, RO, FRONT), circle(c, RI, FRONT), V(BORE, *c)
    mid = Vector((0, *c))
    for i in range(N):
        j = (i + 1) % N; out = (base[i].co + base[j].co) / 2 - mid; out.x = 0
        face([base[i], base[j], lip[j], lip[i]], out); face([lip[i], lip[j], bore[j], bore[i]], (-1, 0, 0))
        face([bore[i], bore[j], end], -out)
        edges.append(bm.edges.get((base[i], base[j])))
for f in bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True)["geom"]:
    if isinstance(f, bmesh.types.BMFace):
        f.normal_update()
        if f.normal.x > 0: f.normal_flip()


def at(x, k):
    """Half width (1) or half height (2) of the middle box at x."""
    p, q = RINGS[4], RINGS[5]; return p[k] + (q[k] - p[k]) * (x - p[0]) / (q[0] - p[0])


def rib(base, top, out):
    b, t = [V(*p) for p in base], [V(*p) for p in top]
    m = sum((v.co for v in b), Vector()) / 4
    face(t, out)
    for i in range(4):
        j = (i + 1) % 4; face([b[i], b[j], t[j], t[i]], (b[i].co + b[j].co) / 2 - m)


for x, hi, lo in ((-.44, .515, -.325), (-.27, .50, -.265), (-.10, .475, -.205), (.06, .445, -.145), (.22, .42, -.085)):
    for s in (1, -1):
        def rect(e, up): return [(X, s * (at(X, 1) + up), z) for X, z in ((x - e, lo - e), (x + e, lo - e), (x + e, hi + e), (x - e, hi + e))]
        rib(rect(.034, -.002), rect(.02, .035), (0, s, 0))
for x in (-.39, -.20, 0, .18):
    def rect(e, ye, up): return [(X, y, at(X, 2) + up) for X, y in ((x - e, -ye), (x + e, -ye), (x + e, ye), (x - e, ye))]
    rib(rect(.028, .275, -.002), rect(.017, .255, .018), (0, 0, 1))
X0, X1 = .565, .94
for turn, (r0, r1, w0, w1) in ((0, (.272, .444, .445, .222)), (1, (.462, .692, .258, .158))):
    for s in (1, -1):
        def put(x, r, w): return V(x, s * r, w) if not turn else V(x, w, s * r)
        n = Vector((r0 - r1, 0, 0)) + (Vector((0, s, 0)) if not turn else Vector((0, 0, s))) * (X1 - X0)
        n.normalize(); th = n * -.018
        o4 = [put(X0, r0, -w0), put(X0, r0, w0), put(X1, r1, w1), put(X1, r1, -w1)]
        i4 = [bm.verts.new(v.co + th) for v in o4]; m = sum((v.co for v in o4), Vector()) / 4
        face(o4, n); face(i4, -n)
        for i in (1, 2, 3):
            j = (i + 1) % 4; face([o4[i], o4[j], i4[j], i4[i]], (o4[i].co + o4[j].co) / 2 - m)
bmesh.ops.triangulate(bm, faces=bm.faces)
me = bpy.data.meshes.new("coarse"); bm.to_mesh(me); o = bpy.data.objects.new("coarse", me); bpy.context.scene.collection.objects.link(o)
bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.object.shade_smooth_by_angle(angle=.7)
print("RESULT coarse", len(me.polygons), "triangles"); save(o, a[1])
