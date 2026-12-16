"""A finished piece made the same left and right: one half is cut off at the middle and the other mirrored over it, with
its paint (user 2026-12-17 on the Grunt 3's hull: "in der Mitte spiegeln"; Tripo builds and paints the halves a little
differently). Both halves share the UVs of the one that stays, so writing or one-sided details would come out twice.
    blender -b --factory-startup --python-exit-code 1 -P mirror_middle.py -- <in.glb> <out.glb> [--keep left|right]
The piece stands as reduce_piece.py leaves it, front along Blender's +x; left and right are those of the front view of
its sheet (sheet_glb.py), left kept by default. The cut is at the middle of its width. Then fit_piece.py as usual."""
import os, sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
source, out = os.path.abspath(args[0]), os.path.abspath(args[1])
side = 1.0 if "--keep" in args and args[args.index("--keep") + 1] == "right" else -1.0  # the front view's right is +y
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=source)
obj = next(o for o in bpy.context.scene.objects if o.type == "MESH")
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
mesh = obj.data
mesh.calc_loop_triangles()
co = np.array([v.co for v in mesh.vertices])
nrm = np.array([n.vector for n in mesh.corner_normals])
uv = np.array([l.uv for l in mesh.uv_layers.active.data])
middle = (co[:, 1].min() + co[:, 1].max()) / 2
new = []
for t in mesh.loop_triangles:
    poly = [np.r_[co[v], nrm[l], uv[l]] for v, l in zip(t.vertices, t.loops)]
    cut = []
    for a, b in zip(poly, poly[1:] + poly[:1]):  # clipped against the middle, everything on an edge in between with it
        da, db = (a[1] - middle) * side, (b[1] - middle) * side
        if da >= 0:
            cut.append(a)
        if (da > 0) != (db > 0) and da != db and min(abs(da), abs(db)) > 1e-7:
            c = a + (b - a) * da / (da - db)
            c[1] = middle
            cut.append(c)
    new += [(cut[0], cut[k], cut[k + 1]) for k in range(1, len(cut) - 1)]
half = np.array(new)
area = np.linalg.norm(np.cross(half[:, 1, :3] - half[:, 0, :3], half[:, 2, :3] - half[:, 0, :3]), axis=1)
half = half[area > 1e-10]
# The normals stay as they are, on the cut too: the baked normal map is made against them, and evened out there they
# left a seam down the Grunt 3's hip.
half[..., 3:6] /= np.maximum(np.linalg.norm(half[..., 3:6], axis=-1, keepdims=True), 1e-9)
other = half[:, ::-1].copy()
other[..., 1], other[..., 4] = 2 * middle - other[..., 1], -other[..., 4]
both = np.concatenate([half, other])
verts, index = np.unique(np.round(both[..., :3].reshape(-1, 3), 6), axis=0, return_inverse=True)
made = bpy.data.meshes.new(mesh.name)
made.from_pydata(verts.tolist(), [], index.reshape(-1, 3).tolist())
layer = made.uv_layers.new(name="UVMap")
layer.data.foreach_set("uv", both[..., 6:8].ravel())
made.polygons.foreach_set("use_smooth", [True] * len(made.polygons))
made.normals_split_custom_set(both[..., 3:6].reshape(-1, 3).tolist())
made.materials.append(mesh.materials[0])
before = len(mesh.loop_triangles)
obj.data = made
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_image_format="AUTO")
print(f"written {out}: {before} -> {len(both)} triangles, cut at {middle:.4f}")
