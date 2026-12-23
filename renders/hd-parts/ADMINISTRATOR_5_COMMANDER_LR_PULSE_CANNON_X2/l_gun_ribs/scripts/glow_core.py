"""Paints the hand-built cannon's core (build_cannon.py) as light: paint_piece.py gives every face the drawing it faces,
which for the core inside the cage is the cage's dark ribs. The core's faces (inside the cage's section at scale
< 0.65, ahead of the block) get flat patches in the colour map's free bottom margin instead: its upper sides blue, its
lower sides blue-white, as the old core, and its front face, the lens, near white. glow_piece.py then reads them as
light (bright and bluish).
    blender -b --factory-startup --python-exit-code 1 -P glow_core.py -- <painted folder>
Rewrites <folder>/model.glb (the one before is kept as model-unlit.glb) and albedo.png."""
import os, shutil, sys
import bpy
import numpy as np

folder = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
glb = os.path.join(folder, "model.glb")
if not os.path.exists(os.path.join(folder, "model-unlit.glb")):
    shutil.copyfile(glb, os.path.join(folder, "model-unlit.glb"))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(folder, "model-unlit.glb"))
obj = next(o for o in bpy.context.scene.objects if o.type == "MESH")
mesh = obj.data

# build_cannon.py's section: a hexagon about (cy, cz), half width 0.453, half height 0.757, flats 0.144 wide
cy, cz, HW, HH, FLAT = 2.436, 4.601, 0.453, 0.757, 0.144
HEX = np.array([(FLAT, -HH), (HW, 0.0), (FLAT, HH), (-FLAT, HH), (-HW, 0.0), (-FLAT, -HH)])
edges = np.roll(HEX, -1, 0) - HEX
normals = np.stack([edges[:, 1], -edges[:, 0]], 1)  # outward for this (counter-clockwise) order
reach = (normals * HEX).sum(1)


def scale(p):
    d = np.array([p[1] - cy, p[2] - cz])
    return float(((normals @ d) / reach).max())


world = [obj.matrix_world @ v.co for v in mesh.vertices]
uv = mesh.uv_layers.active.data
image = next(n.image for m in mesh.materials for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image
             and "albedo" in n.image.name.lower()) if any(True for _ in mesh.materials) else None
if image is None:  # the importer names images after the texture; take the one wired to Base Color
    for m in mesh.materials:
        shader = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        link = shader.inputs["Base Color"].links[0]
        image = link.from_node.image
w, h = image.size
px = np.array(image.pixels[:], np.float32).reshape(h, w, 4)
PATCH = {"upper": ((0.30, 0.62, 1.0), 20), "lower": ((0.80, 0.90, 1.0), 120), "lens": ((0.93, 0.97, 1.0), 220)}
for colour, x0 in PATCH.values():
    px[8:56, x0:x0 + 80, :3] = colour
image.pixels[:] = px.reshape(-1)
image.filepath_raw = os.path.join(folder, "albedo.png"); image.file_format = "PNG"; image.save()
# The importer's image is packed, and the exporter writes the packed bytes, not the pixels changed above: the saved
# file is loaded anew and put in its place.
fresh = bpy.data.images.load(os.path.join(folder, "albedo.png"))
for m in mesh.materials:
    for node in m.node_tree.nodes:
        if node.type == "TEX_IMAGE" and node.image == image:
            node.image = fresh

counts = dict.fromkeys(PATCH, 0)
for poly in mesh.polygons:
    pts = [world[v] for v in poly.vertices]
    # the core's corners all lie on its own section (build_cannon.py's CORE, 0.74): not the muzzle ring's opening
    # (0.7), the ribs' (0.82) or the block's face behind (x 0)
    if min(p.x for p in pts) < 0.02 or not all(0.72 < scale(p) < 0.78 for p in pts):
        continue
    centre = sum(pts, pts[0] * 0) / len(pts)
    n = (obj.matrix_world.to_3x3() @ poly.normal).normalized()
    which = "lens" if abs(n.x) > 0.9 else ("upper" if centre.z > cz else "lower")
    colour, x0 = PATCH[which]
    for li in poly.loop_indices:
        uv[li].uv = ((x0 + 40) / w, 32 / h)
    counts[which] += 1
print("core faces", counts)
if sum(counts.values()) == 0:
    sys.exit("no core faces found")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB")
print("written", glb)
