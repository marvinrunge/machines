"""Fewer triangles for a GLB of named meshes (leg_split.py, overseer_split.py), which mirroring and cutting blow up: the
flat faces they split are joined again first (never across a UV seam), then edges collapse down to the share left.
    blender -b --factory-startup --python-exit-code 1 -P thin_parts.py -- <in.glb> <out.glb> <mesh>=<triangles> [...]
Open edges (a neck cut without a cap) and the line a part was mirrored at (the paint turns back there, a face across it
would show it as streaks) keep their place."""
import bpy, bmesh, sys, math
src, dst, *want = sys.argv[sys.argv.index("--") + 1:]
want = {k: int(v) for k, v in (w.split("=") for w in want)}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)


def folds(bm):
    """The edges where the paint turns back on itself: the two faces lie the other way round in the UVs."""
    uv = bm.loops.layers.uv.active

    def way(f):
        q = [l[uv].uv for l in f.loops]
        return sum(q[i].x * q[i - len(q) + 1].y - q[i - len(q) + 1].x * q[i].y for i in range(len(q))) > 0
    return [e for e in bm.edges if len(e.link_faces) == 2 and way(e.link_faces[0]) != way(e.link_faces[1])]


for o in [x for x in bpy.data.objects if x.type == "MESH"]:
    name = o.name.split(".")[0]; first = len(o.data.polygons)
    if name in want:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        for e in folds(bm):
            e.seam = True
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.5), verts=bm.verts[:], edges=bm.edges[:], delimit={"UV", "SEAM"})
        bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
        flat = len(o.data.polygons)
        if flat > want[name]:
            keep = o.vertex_groups.new(name="keep"); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
            edge = list({v.index for v in bm.verts if v.is_boundary} | {v.index for e in folds(bm) for v in e.verts}); bm.free()
            keep.add([v.index for v in o.data.vertices], 1.0, "REPLACE")
            if edge:
                keep.add(edge, 0.0, "REPLACE")
            m = o.modifiers.new("thin", "DECIMATE"); m.ratio = want[name] / flat; m.use_collapse_triangulate = True
            if edge:
                m.vertex_group = "keep"
            bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.modifier_apply(modifier="thin"); o.select_set(False)
            o.vertex_groups.clear()
        for p in o.data.polygons:
            p.use_smooth = True
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); o.select_set(False)
        print("RESULT", name, first, "->", flat, "->", len(o.data.polygons))
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", export_apply=True)
