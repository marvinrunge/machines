"""Cuts the Overseer 3's one-piece leg at the knee and the ankle into thigh, shin and toe, each cut closed with a dark
cap, as one GLB of meshes named after the rig's nodes (fit_piece.py cuts by those names).
    blender -b --factory-startup --python-exit-code 1 -P leg_split.py -- <in.glb> <out.glb> <node prefix, e.g. l3>
The leg stands with its width along y, the shin outside at +x. The cuts are lines in the side view (x, z), as shares of
the leg's box: over the knee's pin and under the ankle's."""
import bpy, bmesh, sys
import numpy as np
from mathutils import Vector, geometry
src, dst, pre = sys.argv[sys.argv.index("--") + 1:][:3]
KNEE = ((.722, 1.0), (.535, .945))  # from the leg's top to the inner corner under the knee
ANKLE = ((1.0, .506), (.79, .522))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.data.objects if x.type == "MESH")
bpy.context.view_layer.objects.active = o; o.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = o.data; mat = me.materials[0]
co = np.array([v.co for v in me.vertices]); lo, hi = co.min(0), co.max(0)
at = lambda p: Vector((lo[0] + p[0] * (hi[0] - lo[0]), 0, lo[2] + p[1] * (hi[2] - lo[2])))
im = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].links[0].from_node
while im.type != "TEX_IMAGE":
    im = next(i for i in im.inputs if i.links).links[0].from_node
im = im.image; w, h = im.size; px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[..., :3]
best = None
for f in me.polygons:  # a plain dark spot of the paint for the caps
    q = np.array([me.uv_layers.active.data[l].uv for l in f.loop_indices]); m = q.mean(0)
    c = np.array([px[int(v * h) % h, int(u * w) % w] for u, v in [m, *(m + (q - m) * .5)]])
    if c.max() < .3 and np.ptp(c, 0).max() < .1 and (best is None or f.area > best[0]):
        best = (f.area, m)
uvn = me.uv_layers.active.name
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
plane = []
for a, b in (KNEE, ANKLE):
    a, b = at(a), at(b); no = Vector((-(b - a).z, 0, (b - a).x))
    plane.append((a, b, (no if no.z > 0 else -no).normalized()))
for k, (a, b, no) in enumerate(plane):  # only the faces about the joint are cut
    r = .06 * (hi[0] - lo[0])
    fs = [f for f in bm.faces if min(v.co.x for v in f.verts) < max(a.x, b.x) + r and max(v.co.x for v in f.verts) > min(a.x, b.x)]
    geom = list({e for f in fs for e in f.edges} | {v for f in fs for v in f.verts}) + fs
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=a, plane_no=no)


def side(f):
    c = f.calc_center_median(); (ka, kb, kn), (aa, ab, an) = plane
    if ((c - ka).dot(kn) > 0 or c.x < min(ka.x, kb.x)) and c.z > at((0, .72)).z:
        return "thigh"
    return "toe" if (c - aa).dot(an) < 0 else "shin"


bm.faces.ensure_lookup_table(); names = [side(f) for f in bm.faces]
for name in ("thigh", "shin", "toe"):
    q = bm.copy(); q.faces.ensure_lookup_table(); uv = q.loops.layers.uv[uvn]
    bmesh.ops.delete(q, geom=[f for f in q.faces if names[f.index] != name], context="FACES")
    centre = sum((v.co for v in q.verts), Vector()) / len(q.verts)
    for k, (a, b, no) in enumerate(plane):
        edges = [e for e in q.edges if e.is_boundary and all(abs((v.co - a).dot(no)) < 2e-3 for v in e.verts)]
        if len(edges) < 3:
            continue
        ax = (b - a).normalized()
        pts = [Vector(((v.co - a).dot(ax), v.co.y)) for v in {v for e in edges for v in e.verts}]
        ring = [pts[i] for i in geometry.convex_hull_2d(pts)]
        f = q.faces.new([q.verts.new(a + ax * p.x + Vector((0, p.y, 0))) for p in ring]); f.normal_update()
        if f.normal.dot(centre - a) > 0:
            f.normal_flip()
        for l in f.loops:
            l[uv].uv = Vector(best[1])
        print("RESULT", name, "cut", k, "edges", len(edges), "cap corners", len(ring))
    bmesh.ops.triangulate(q, faces=[f for f in q.faces if len(f.verts) > 3])
    m = bpy.data.meshes.new(pre + "_" + name); q.to_mesh(m); q.free(); m.materials.append(mat)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new(pre + "_" + name, m))
    x, z = [v.co.x for v in m.vertices], [v.co.z for v in m.vertices]
    print("RESULT", name, len(m.polygons), "x %.2f..%.2f z %.2f..%.2f" % (min(x), max(x), min(z), max(z)))
bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB")
