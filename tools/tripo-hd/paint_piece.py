"""A piece's chosen redraw laid onto the piece's own old shape as a new texture: for a piece that is a plain box, where
a new mesh gains nothing and Meshy fails (the eye box, user 2026-12-07: "Augenboxen auch neu texturieren und etwas an
das Design anpassen"; Meshy built a thin frame or slab of it twice). The shape, and so the place of the eyes, stays
exactly the original's.
    blender -b --factory-startup -P paint_piece.py -- <piece.glb> <redraw sheet.png> <out folder> [--eyes] [--as-is] [--rim 0.04]
<piece.glb> is the piece as part_sheets.py exported it, the sheet its 2x2 redraw. Every face takes the view it faces
(front, side, back, other side, by the cameras of sheet_glb.py); a face that looks up or down takes the side view,
its depth along the picture. Within a view the piece's bounding box is laid onto the redraw's, so a redraw drawn a
little larger or moved still fits. Writes <out>/model.glb with albedo.png (the sheet, its white background filled
from the piece's rim, so a cut corner of the drawing leaves no white on a square face), normal.png (relief from the
picture's light and dark: seams and vents sink) and orm.png. --eyes blacks the lit eyes out of the front view
(blank_eyes.py): the game lays its own eyes before the screen. --as-is keeps the mesh's own winding, for a piece that
is not a box (a weapon: the back of its muzzle ring faces the piece's middle and would be turned inside out).
--rim <share> paints a face that looks up or down with what the side view shows just under (or over) it, drawn
straight across the piece's width: armour stays armour and a cage's ribs run on over its top. The colour of each
column is the median of a band of the side view (from half of <share> to 3.5 times <share> of the piece's height in
from the face, so a chipped edge or a rivet leaves no stripe), kept as a strip in the sheet's free margin. Without it such a face gets the whole side view squeezed into its width, which is right for a
box's lid and streaks on a piece with steps (user 2026-12-07 on the painted pulse cannon: fix the top first).
fit_piece.py lays the result into the built export like a Meshy mesh, with --turn 270 (this GLB keeps the frame of
<piece.glb>, front along +x)."""
import os, sys
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blank_eyes import BLACK, background, glass

args = sys.argv[sys.argv.index("--") + 1:]
eyes = "--eyes" in args
as_is = "--as-is" in args
rim = float(args[args.index("--rim") + 1]) if "--rim" in args else None
source, sheet, out = [os.path.abspath(a) for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] != "--rim")][:3]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=source)
tris = []
for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
    o.data.calc_loop_triangles()
    co = np.array([o.matrix_world @ v.co for v in o.data.vertices])
    tris += [co[list(t.vertices)] for t in o.data.loop_triangles]
tris = np.array(tris)  # triangles x corners x xyz, Blender's frame (z up; the piece's front along +x)
lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
centre = (lo + hi) / 2


def outward(tris):
    """The triangles wound so that they face away from the piece's middle (a box), and the way each faces."""
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    inward = ((tris.mean(1) - centre) * n).sum(1) < 0
    if as_is:
        inward[:] = False
    tris[inward] = tris[inward][:, ::-1]
    n[inward] *= -1
    return tris, n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


tris, normal = outward(tris)

# the sheet: its cells' pictures, each with the piece's bounding box in it
image = bpy.data.images.load(sheet)
w, h = image.size
px = np.array(image.pixels[:], np.float32).reshape(h, w, 4)[..., :3].copy()  # rows from the bottom
piece = np.zeros((h, w), bool)
boxes, pane = [], None
for cell in range(4):
    row, col = divmod(cell, 2)
    rows, cols = slice((1 - row) * (h // 2), (2 - row) * (h // 2)), slice(col * (w // 2), (col + 1) * (w // 2))
    part = px[rows, cols]
    if eyes and cell == 0:
        screen = glass(part)
        if screen is None:
            sys.exit(f"{sheet}: no lit eyes in the front view")
        part[screen] = BLACK
    there = ~background(part)[0]
    piece[rows, cols] = there
    ys, xs = np.where(there.any(1))[0], np.where(there.any(0))[0]
    boxes.append((xs[0] / (w // 2), (xs[-1] + 1) / (w // 2), ys[0] / (h // 2), (ys[-1] + 1) / (h // 2)))
    if eyes and cell == 0:  # the screen's place within the drawing, 0 to 1: where the glass fills most of a row or column
        gx, gy = np.where(screen.sum(0) > screen.sum(0).max() / 2)[0], np.where(screen.sum(1) > screen.sum(1).max() / 2)[0]
        pane = ((gx[0] - xs[0]) / len(xs), (gx[-1] + 1 - xs[0]) / len(xs), (gy[0] - ys[0]) / len(ys), (gy[-1] + 1 - ys[0]) / len(ys))

# the cameras of sheet_glb.py: front from +x, side from +y, back from -x, other side from -y; each picture's right
UP = np.array([0.0, 0.0, 1.0])
looks = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))]
rights = [np.cross(UP, b) for b in looks]
corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])


def share(points, axis):
    """Where the points lie along an axis between the piece's two ends, 0 to 1, a little inside both."""
    ends = corners @ axis
    return 0.01 + 0.98 * (points @ axis - ends.min()) / (ends.max() - ends.min())


# The eyes' own picture stands a little before the front plate and hides it but for a rim. It is left out here (the
# game keeps the original's), and the plate behind it is cut in nine, so that the drawn frame fills exactly the rim
# that shows and the drawn screen lies behind the eyes: laid on whole, most of the frame would hide behind them.
given = {}
if eyes:
    front = np.where(normal @ looks[0] > 0.9)[0]
    depth = np.round(tris[front].mean(1) @ looks[0], 4)
    levels = np.unique(depth)
    if len(levels) > 1:
        lid, plate = front[depth == levels[-1]], front[depth == levels[-2]]
        ends = lambda which, axis: ((tris[which].reshape(-1, 3) @ axis).min(), (tris[which].reshape(-1, 3) @ axis).max())
        (a0, a1), (b0, b1) = ends(plate, rights[0]), ends(plate, UP)
        (e0, e1), (f0, f1) = ends(lid, rights[0]), ends(lid, UP)
        if a0 < e0 < e1 < a1 and b0 < f0 < f1 < b1:
            xs, ys = (a0, e0, e1, a1), (b0, f0, f1, b1)
            su, sv = (0, pane[0], pane[1], 1), (0, pane[2], pane[3], 1)
            new, shares = [], []
            for i in range(3):
                for j in range(3):
                    for quad in (((i, j), (i + 1, j), (i + 1, j + 1)), ((i, j), (i + 1, j + 1), (i, j + 1))):
                        new.append([levels[-2] * looks[0] + xs[a] * rights[0] + ys[b] * UP for a, b in quad])
                        shares.append(([su[a] for a, _ in quad], [sv[b] for _, b in quad]))
            keep = np.setdiff1d(np.arange(len(tris)), np.concatenate([lid, plate]))
            given = {len(keep) + k: s for k, s in enumerate(shares)}
            tris, normal = outward(np.concatenate([tris[keep], np.array(new)]))
            print(f"eyes: their picture left out, the plate behind cut in nine; the screen fills {np.round(pane, 3).tolist()} of the drawing")
        else:
            tris, normal = outward(tris[np.setdiff1d(np.arange(len(tris)), lid)])
            print("eyes: their picture left out; the plate behind is no larger, painted whole")
    else:
        print("eyes: no picture of their own before the front; painted whole")

uv = np.zeros((len(tris), 3, 2))
strips = {}
for t, (tri, n) in enumerate(zip(tris, normal)):
    facing = [n @ b for b in looks]
    if t in given:
        cell, (across, along) = 0, [0.01 + 0.98 * np.array(s, float) for s in given[t]]
    elif abs(n[2]) > max(facing):  # looks up or down: the side view, the piece's width in place of its height
        cell, across, along = 1, share(tri, rights[1]), share(tri, looks[1] * np.sign(n[2]))
        if rim is not None:  # a strip of its own, made below from the side view just inside the face's height
            strips[t] = (round(float(share(tri, UP).mean()), 2), float(np.sign(n[2])))
    else:
        cell = int(np.argmax(facing))
        across, along = share(tri, rights[cell]), share(tri, UP)
    row, col = divmod(cell, 2)
    x0, x1, y0, y1 = boxes[cell]
    uv[t, :, 0] = (col + x0 + across * (x1 - x0)) / 2
    uv[t, :, 1] = ((1 - row) + y0 + along * (y1 - y0)) / 2

# the background filled from the piece's rim outwards, then with the piece's mean colour
known, colour = piece.copy(), px * piece[..., None]
for _ in range(max(8, w // 20)):
    total, count = np.zeros_like(colour), np.zeros((h, w), np.float32)
    for shift, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
        total += np.roll(colour, shift, axis) * np.roll(known, shift, axis)[..., None]
        count += np.roll(known, shift, axis)
    new = ~known & (count > 0)
    colour[new] = total[new] / count[new][:, None]
    known |= new
colour[~known] = px[piece].mean(0)
if strips:
    cell_h, cell_w = h // 2, w // 2
    x0, x1, y0, y1 = boxes[1]
    levels = sorted(set(strips.values()))
    free = h // 2 + int(np.ceil(y1 * cell_h)) + 4  # the side view's cell above the piece
    tall = min(16, (h - free) // len(levels))
    if tall < 4:
        sys.exit(f"{len(levels)} heights of faces that look up or down: no room for their strips")
    row_of = {}
    for k, (level, sign) in enumerate(levels):
        a, b = sorted((level - sign * rim * 0.5, level - sign * rim * 3.5))
        r0, r1 = [h // 2 + int((y0 + np.clip(v, 0.01, 0.99) * (y1 - y0)) * cell_h) for v in (a, b)]
        colour[free + k * tall:free + (k + 1) * tall, cell_w:] = np.median(colour[r0:max(r1, r0 + 1), cell_w:], axis=0)[None]
        row_of[(level, sign)] = (free + k * tall + tall / 2) / h
    for t, key in strips.items():
        uv[t, :, 1] = row_of[key]
    print(f"rim: {len(strips)} faces look up or down, at {len(levels)} heights, strips {tall} px tall")
light = colour @ np.array([0.299, 0.587, 0.114], np.float32)
soft = light.copy()
for _ in range(2):
    soft = (soft + np.roll(soft, 1, 0) + np.roll(soft, -1, 0) + np.roll(soft, 1, 1) + np.roll(soft, -1, 1)) / 5
STEEP = 3.0  # how much relief the picture's light and dark give
bump = np.stack([-(np.roll(soft, -1, 1) - np.roll(soft, 1, 1)) * STEEP, -(np.roll(soft, -1, 0) - np.roll(soft, 1, 0)) * STEEP,
                 np.full_like(soft, 0.25)], -1)
bump = bump / np.linalg.norm(bump, axis=-1, keepdims=True) * 0.5 + 0.5
spread = colour.max(-1) - colour.min(-1)
bare, pane = (spread < 0.12) & (light > 0.35), light < 0.03  # bare metal where the paint is gone; the screen's glass
orm = np.stack([np.ones_like(light), np.where(pane, 0.12, np.where(bare, 0.42, 0.62)),
                np.where(pane, 0.0, np.where(bare, 0.85, 0.12))], -1)


def saved(name, rgb, data):
    picture = bpy.data.images.new(name, w, h, alpha=False)
    if data:
        picture.colorspace_settings.name = "Non-Color"
    picture.pixels[:] = np.concatenate([rgb, np.ones((h, w, 1), np.float32)], -1).astype(np.float32).reshape(-1)
    picture.filepath_raw = os.path.join(out, name + ".png"); picture.file_format = "PNG"; picture.save()
    return picture


mesh = bpy.data.meshes.new("piece")
mesh.from_pydata(tris.reshape(-1, 3).tolist(), [], [(3 * t, 3 * t + 1, 3 * t + 2) for t in range(len(tris))])
layer = mesh.uv_layers.new(name="UVMap")
layer.data.foreach_set("uv", uv.reshape(-1))  # one loop a corner, in the corners' order
obj = bpy.data.objects.new("piece", mesh)
bpy.context.scene.collection.objects.link(obj)
mat = bpy.data.materials.new("painted"); mat.use_nodes = True
tree = mat.node_tree
shader = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")


def picture(name, rgb, data):
    node = tree.nodes.new("ShaderNodeTexImage"); node.image = saved(name, rgb, data)
    return node


tree.links.new(picture("albedo", colour, False).outputs["Color"], shader.inputs["Base Color"])
split = tree.nodes.new("ShaderNodeSeparateColor")
tree.links.new(picture("orm", orm, True).outputs["Color"], split.inputs[0])
tree.links.new(split.outputs[1], shader.inputs["Roughness"]); tree.links.new(split.outputs[2], shader.inputs["Metallic"])
relief = tree.nodes.new("ShaderNodeNormalMap")
tree.links.new(picture("normal", bump, True).outputs["Color"], relief.inputs["Color"])
tree.links.new(relief.outputs["Normal"], shader.inputs["Normal"])
mesh.materials.append(mat)
for o in list(bpy.context.scene.objects):
    if o != obj:
        bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=os.path.join(out, "model.glb"), export_format="GLB")
print(f"written {os.path.join(out, 'model.glb')}: {len(tris)} triangles, views' boxes {np.round(boxes, 3).tolist()}")
