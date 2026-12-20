"""A finished piece made the same left and right: one half is cut off at the middle and the other mirrored over it, with
its paint (user 2026-12-17 on the Grunt 3's hull: "in der Mitte spiegeln"; Tripo builds and paints the halves a little
differently). Both halves share the UVs of the one that stays, so writing or one-sided details would come out twice.
    blender -b --factory-startup --python-exit-code 1 -P mirror_middle.py -- <in.glb> <out.glb> [--keep left|right|top|bottom] [--at 0.5]
The piece stands as reduce_piece.py leaves it, front along Blender's +x; left and right are those of the front view of
its sheet (sheet_glb.py), left kept by default. The cut is at the middle of its width. --keep top or bottom cuts at the
middle of its height instead and mirrors that half down or up (user 2026-12-20 on the Knight 4's plasma cannon:
"die oberseite der plasma waffe nach unten spiegeln"). --at moves the cut: the share of the width or height from its
low end (a cut at 0.3 with --keep top makes the piece 1.4 times as tall: "etwas weiter unten gespiegelt").
Then fit_piece.py as usual."""
import os, sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
source, out = os.path.abspath(args[0]), os.path.abspath(args[1])
keep = args[args.index("--keep") + 1] if "--keep" in args else "left"
side = 1.0 if keep in ("right", "top") else -1.0  # the front view's right is +y, up is +z
AX = 2 if keep in ("top", "bottom") else 1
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
at = float(args[args.index("--at") + 1]) if "--at" in args else 0.5
middle = co[:, AX].min() + at * (co[:, AX].max() - co[:, AX].min())
new = []
for t in mesh.loop_triangles:
    poly = [np.r_[co[v], nrm[l], uv[l]] for v, l in zip(t.vertices, t.loops)]
    cut = []
    for a, b in zip(poly, poly[1:] + poly[:1]):  # clipped against the middle, everything on an edge in between with it
        da, db = (a[AX] - middle) * side, (b[AX] - middle) * side
        if da >= 0:
            cut.append(a)
        if (da > 0) != (db > 0) and da != db and min(abs(da), abs(db)) > 1e-7:
            c = a + (b - a) * da / (da - db)
            c[AX] = middle
            cut.append(c)
    new += [(cut[0], cut[k], cut[k + 1]) for k in range(1, len(cut) - 1)]
half = np.array(new)
area = np.linalg.norm(np.cross(half[:, 1, :3] - half[:, 0, :3], half[:, 2, :3] - half[:, 0, :3]), axis=1)
half = half[area > 1e-10]
# The normals stay as they are, on the cut too: the baked normal map is made against them, and evened out there they
# left a seam down the Grunt 3's hip.
half[..., 3:6] /= np.maximum(np.linalg.norm(half[..., 3:6], axis=-1, keepdims=True), 1e-9)
other = half[:, ::-1].copy()
other[..., AX], other[..., AX + 3] = 2 * middle - other[..., AX], -other[..., AX + 3]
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
