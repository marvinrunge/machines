"""Cuts the Overseer's one-piece models into its rig's nodes, as one GLB of named meshes for fit_piece.py.
    blender -b --factory-startup --python-exit-code 1 -P overseer_split.py -- hull <in.glb> <out.glb> [waist 0.3725] [neck 0.695]
    blender -b --factory-startup --python-exit-code 1 -P overseer_split.py -- gun  <in.glb> <out.glb>
hull: hip, body and head, parted at the waist and the neck (shares of the height); the waist is closed with dark
caps, so the body can turn on the hip without showing its inside. The antennas beside the head stay on the body.
top: body and head only, for a hull drawn without its hip (the Overseer 3: hex_dish.py); the waist is not used.
gun: the barrel (recoil) out of the plate it runs through (r_gun): what lies wholly within the barrel's own width and
height; the cooling block stays with the plate."""
import bpy, bmesh, sys
import numpy as np
from mathutils import Vector, geometry
kind, src, dst, *more = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
o = next(x for x in bpy.data.objects if x.type == "MESH")
bpy.context.view_layer.objects.active = o; o.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
me = o.data; mat = me.materials[0]
co = np.array([v.co for v in me.vertices]); lo, hi = co.min(0), co.max(0)
uvn = me.uv_layers.active.name


def dark_uv():
    """A spot of the paint that is evenly dark: the middle of the largest triangle with a dark, plain colour."""
    tree = mat.node_tree
    bs = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    link = bs.inputs["Base Color"].links[0].from_node
    while link.type != "TEX_IMAGE": link = next(i for i in link.inputs if i.links).links[0].from_node
    im = link.image; w, h = im.size; px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[..., :3]
    best = None
    for f in me.polygons:
        q = np.array([me.uv_layers.active.data[l].uv for l in f.loop_indices]); m = q.mean(0)
        c = np.array([px[int(v * h) % h, int(u * w) % w] for u, v in [m, *(m + (q - m) * .5)]])
        if c.max() < 0.36 and np.ptp(c, 0).max() < 0.08 and (c.max(1) - c.min(1)).max() < .05 and (best is None or f.area > best[0]): best = (f.area, m)
    print("RESULT cap paint", best); return best[1]


def make(name, bm):
    m = bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); m.materials.append(mat)
    x = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(x)
    print("RESULT", name, len(m.polygons), [round(max(v.co[i] for v in m.vertices) - min(v.co[i] for v in m.vertices), 3) for i in range(3)])


if kind in ("hull", "top"):
    waist, neck = (float(more[0]) if more else .3725), (float(more[1]) if len(more) > 1 else .695)
    zw, zn = lo[2] + waist * (hi[2] - lo[2]), lo[2] + neck * (hi[2] - lo[2]); u = dark_uv()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    uv = bm.loops.layers.uv[uvn]
    if kind == "hull":
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=(0, 0, zw), plane_no=(0, 0, 1))
    mid = lambda f: f.calc_center_median()

    def comps(faces):
        left, out = set(faces), []
        while left:
            c = [left.pop()]; i = 0
            while i < len(c):
                for e in c[i].edges:
                    for g in e.link_faces:
                        if g in left: left.remove(g); c.append(g)
                i += 1
            out.append(c)
        return sorted(out, key=len, reverse=True)
    name_of = {f: "body" for f in bm.faces}
    # The largest connected piece under the waist is the hip, the largest over the neck the head; what else lies there
    # (the body's lower rim, the antennas) belongs to the body.
    if kind == "hull":
        for f in comps([f for f in bm.faces if mid(f).z < zw])[0]: name_of[f] = "hip"
    for f in comps([f for f in bm.faces if mid(f).z > zn])[0]: name_of[f] = "head"
    bm.faces.ensure_lookup_table(); bm.faces.index_update(); names = [name_of[f] for f in bm.faces]
    for name in ("hip", "body", "head")[kind == "top":]:
        q = bm.copy(); q.faces.ensure_lookup_table(); uv = q.loops.layers.uv[uvn]
        bmesh.ops.delete(q, geom=[f for f in q.faces if names[f.index] != name], context="FACES")
        if name != "head" and kind == "hull":  # the head does not turn on the body: no caps there
            up = name == "hip"
            edges = [e for e in q.edges if e.is_boundary and all(abs(v.co.z - zw) < 1e-5 for v in e.verts)]
            flat = {v for e in edges for v in e.verts}
            # One plate on the outline's convex hull, near-straight runs taken out: the cut has over a hundred corners.
            ring = [flat_v.co.xy.copy() for flat_v in flat]
            if up:  # the cut also runs along the body's lower rim: no wider than the hip is a hand below it
                neckline = [v.co for v in q.verts if zw - .03 * (hi[2] - lo[2]) < v.co.z < zw - .012 * (hi[2] - lo[2])]
                for c in ring:
                    for k in (0, 1): c[k] = min(max(c[k], min(v[k] for v in neckline)), max(v[k] for v in neckline))
            ring = [ring[i] for i in geometry.convex_hull_2d(ring)]
            while len(ring) > 6:
                bend = [abs((ring[i] - ring[i - 1]).cross(ring[(i + 1) % len(ring)] - ring[i])) for i in range(len(ring))]
                if min(bend) > 6e-4: break
                ring.pop(bend.index(min(bend)))
            caps = [q.faces.new([q.verts.new((c.x, c.y, zw)) for c in ring])]; caps[0].normal_update()
            for f in caps:
                f.smooth = False
                if (f.normal.z > 0) != up: f.normal_flip()
                for l in f.loops: l[uv].uv = Vector(u)
            print("RESULT", name, "edge", len(edges), "cap", len(caps))
        bmesh.ops.triangulate(q, faces=[f for f in q.faces if len(f.verts) > 3])
        make(name, q)
else:
    s = (co - lo) / (hi - lo)
    base = bmesh.new(); base.from_mesh(me)
    front = more[0] if more else "low"  # which end of x the muzzle is at
    def barrel(f):
        q = s[[v.index for v in f.verts]]
        x = q[:, 0] if front == "low" else 1 - q[:, 0]
        return q[:, 1].min() > .325 and q[:, 1].max() < .68 and q[:, 2].min() > .24 and q[:, 2].max() < .80 and x.max() < .80
    for name, want in (("recoil", True), ("r_gun", False)):
        bm = base.copy(); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if barrel(f) != want], context="FACES"); make(name, bm)
bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB")
