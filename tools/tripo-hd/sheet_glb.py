"""A 2x2 reference sheet of a GLB for Gemini, like the hull sheets: top left FRONT (looking down the +x axis, the
muzzle of a weapon), top right SIDE, bottom left BACK, bottom right the OTHER SIDE; eye level, orthographic, the same
scale in every cell, white background. Writes the four cells next to <out.png> as <out>-1..4.png and the sheet.
With a turn (degrees about the vertical, counted in Blender's frame from +x towards +y) the four views are taken round
a piece that stands slanted on its machine, a leg reaching out at a corner: FRONT then looks along the turned +x.
    blender -b --factory-startup -P sheet_glb.py -- <model.glb> <out.png> [cell px] [turn]"""
import bpy, sys, math, os
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
path, out = args[0], args[1]
CELL = int(args[2]) if len(args) > 2 else 1024
TURN = Matrix.Rotation(math.radians(float(args[3])), 3, "Z") if len(args) > 3 else Matrix.Identity(3)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
# The box is measured in the turned frame, so a slanted piece fills its cells as a straight one does.
pts = [TURN.inverted() @ (o.matrix_world @ v.co) for o in obs for v in o.data.vertices]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
centre, size = TURN @ ((lo + hi) / 2), hi - lo
sc = bpy.context.scene
engines = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
sc.render.resolution_x = sc.render.resolution_y = CELL
sc.view_settings.view_transform = "Standard"
# Rendered on nothing and laid on white afterwards, so the piece's outline is known exactly (<out>-mask.png, which
# check_sheet.py measures a redraw against): white paint on the piece cannot be told from a white background.
sc.render.film_transparent = True
sc.render.image_settings.color_mode = "RGBA"
w = bpy.data.worlds.new("w"); w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1.0; sc.world = w
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = max(size) * 1.25
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 2.5
sc.collection.objects.link(sun)
target = bpy.data.objects.new("target", None); target.location = centre; sc.collection.objects.link(target)
for o in (cam, sun):
    c = o.constraints.new("TRACK_TO"); c.target = target; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
far = max(size) * 10
base = os.path.splitext(out)[0]
cells = []
# glTF: y up; the camera sits where it looks from: front +x, side -z, back -x, other side +z
for k, d in enumerate((Vector((1, 0, 0)), Vector((0, 0, -1)), Vector((-1, 0, 0)), Vector((0, 0, 1))), 1):
    # Blender imports glTF y-up as z-up: glTF (x, y, z) -> Blender (x, -z, y)
    b = TURN @ Vector((d.x, -d.z, d.y))
    cam.location = centre + b * far
    sun.location = centre + (b + Vector((0, 0, 0.8))) * far
    sc.render.filepath = f"{base}-{k}.png"
    bpy.ops.render.render(write_still=True)
    cells.append(sc.render.filepath)
# the sheet: 2x2 of the cells
sheet = bpy.data.images.new("sheet", CELL * 2, CELL * 2)
import numpy as np
px = np.ones((CELL * 2, CELL * 2, 4), np.float32)
mask = np.zeros((CELL * 2, CELL * 2, 4), np.float32); mask[..., 3] = 1
for k, f in enumerate(cells):
    im = bpy.data.images.load(f)
    a = np.array(im.pixels[:], np.float32).reshape(CELL, CELL, 4)
    alpha = a[..., 3:4]
    a = np.concatenate([a[..., :3] * alpha + (1 - alpha), np.ones_like(alpha)], axis=2)  # on white
    im.pixels[:] = a.reshape(-1); im.save()
    row, col = divmod(k, 2)
    # Blender's pixels start bottom left: the top row of the sheet is the upper half
    y0 = (1 - row) * CELL
    px[y0:y0 + CELL, col * CELL:(col + 1) * CELL] = a
    mask[y0:y0 + CELL, col * CELL:(col + 1) * CELL, :3] = alpha > 0.5
sheet.pixels[:] = px.reshape(-1)
sheet.filepath_raw = out; sheet.file_format = "PNG"; sheet.save()
outline = bpy.data.images.new("mask", CELL * 2, CELL * 2)
outline.pixels[:] = mask.reshape(-1)
outline.filepath_raw = base + "-mask.png"; outline.file_format = "PNG"; outline.save()
print("written", out, "size", tuple(round(x, 3) for x in size))
