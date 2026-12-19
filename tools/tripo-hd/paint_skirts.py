"""A track's side plates (*_trs) painted with their drawing in a track piece's chosen redraw, the belt left as it is
(user 2026-12-16 on the Grunt 3: only the outer plate from the picture, on the reworked belt). The plates' shape stays:
the side view of the redraw is cut out along the sheet's own outline, its background filled from the plate's rim, and
laid flat onto both faces of every plate; left, right, inner and outer share the one picture. Links drawn standing out
beyond the plate fall outside the outline and are left away.
    blender -b --factory-startup --python-exit-code 1 -P paint_skirts.py -- <classic> <id> <piece folder> <texture name> [normal.png]
[normal.png] takes the place of the relief read off the picture: Tripo's, made by tripo_generate_pbr on one plate exported
with this picture and these UVs (the Grunt 3). Its roughness and metal map is left away: smooth as glass, in shapes that
are not the drawing's.
Run it after belt_overhauled.py (which lays the plates anew), then race-recolour.ps1 -Only <texture name> and
race_built.py. Writes classic/meshy/textures/<texture name>/ (albedo, normal, orm) and the red built export."""
import json, os, shutil, sys
import bpy
import numpy as np

classic, model_id, folder, name = sys.argv[sys.argv.index("--") + 1:][:4]
given = (sys.argv[sys.argv.index("--") + 1:] + [None] * 5)[4]
SIZE = (1024, 512)  # the picture's width and height; the plate fills it but for a margin
PAD = 12
STEEP = 3.0  # relief from the picture's light and dark, as paint_piece.py


def load(path):
    image = bpy.data.images.load(os.path.abspath(path))
    w, h = image.size
    return np.array(image.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy()  # top row first


sheet, mask = load(os.path.join(folder, "chosen.png")), load(os.path.join(folder, "sheet-mask.png"))[..., 0] > 0.5
h, w = mask.shape
cell = mask[:h // 2, w // 2:]  # the view from +y: the machine's front to the left
ys, xs = np.where(cell.any(1))[0], np.where(cell.any(0))[0]
box = np.array([xs[0], xs[-1] + 1, ys[0], ys[-1] + 1], float)
scale = sheet.shape[0] / h
W, H = SIZE
px = np.arange(W) + 0.5
py = np.arange(H) + 0.5
sx = (w // 2 + box[0] + (px - PAD) / (W - 2 * PAD) * (box[1] - box[0]))
sy = (box[2] + (py - PAD) / (H - 2 * PAD) * (box[3] - box[2]))


def sample(a, k):
    """Bilinear at (sy, sx), both in the mask's pixels; <k> scales them to the picture's."""
    y, x = sy * k - 0.5, sx * k - 0.5
    y0, x0 = np.floor(y).astype(int), np.floor(x).astype(int)
    fy, fx = (y - y0)[:, None], (x - x0)[None, :]
    if a.ndim == 3:
        fy, fx = fy[..., None], fx[..., None]
    g = lambda j, i: a[np.clip(j, 0, a.shape[0] - 1)][:, np.clip(i, 0, a.shape[1] - 1)]
    return (g(y0, x0) * (1 - fx) + g(y0, x0 + 1) * fx) * (1 - fy) + (g(y0 + 1, x0) * (1 - fx) + g(y0 + 1, x0 + 1) * fx) * fy


colour = sample(sheet, scale)
known = sample(mask.astype(np.float32), 1.0) > 0.999
for _ in range(3):  # a little in from the rim, where the drawn belt's shadow begins
    known = known & np.roll(known, 1, 0) & np.roll(known, -1, 0) & np.roll(known, 1, 1) & np.roll(known, -1, 1)
mean = colour[known].mean(0)
colour = colour * known[..., None]
for _ in range(80):
    total, count = np.zeros_like(colour), np.zeros((H, W), np.float32)
    for shift, axis in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
        total += np.roll(colour, shift, axis) * np.roll(known, shift, axis)[..., None]
        count += np.roll(known, shift, axis)
    new = ~known & (count > 0)
    colour[new] = total[new] / count[new][:, None]
    known = known | new
colour[~known] = mean
light = colour @ np.array([0.299, 0.587, 0.114], np.float32)
soft = light.copy()
for _ in range(2):
    soft = (soft + np.roll(soft, 1, 0) + np.roll(soft, -1, 0) + np.roll(soft, 1, 1) + np.roll(soft, -1, 1)) / 5
# green up: the picture's rows run downwards here
bump = np.stack([-(np.roll(soft, -1, 1) - np.roll(soft, 1, 1)) * STEEP, (np.roll(soft, -1, 0) - np.roll(soft, 1, 0)) * STEEP,
                 np.full_like(soft, 0.25)], -1)
bump = bump / np.linalg.norm(bump, axis=-1, keepdims=True) * 0.5 + 0.5
bare = (colour.max(-1) - colour.min(-1) < 0.12) & (light > 0.35)
orm = np.stack([np.ones_like(light), np.where(bare, 0.42, 0.62), np.where(bare, 0.85, 0.12)], -1)
out = os.path.join(classic, "meshy", "textures", name)
os.makedirs(out, exist_ok=True)
for key, rgb, data in (("albedo", colour, False), ("normal", bump, True), ("orm", orm, True)):
    image = bpy.data.images.new(key, W, H, alpha=False)
    if data:
        image.colorspace_settings.name = "Non-Color"
    image.pixels[:] = np.concatenate([rgb[::-1], np.ones((H, W, 1), np.float32)], -1).astype(np.float32).ravel()
    image.filepath_raw = os.path.abspath(os.path.join(out, key + ".png")); image.file_format = "PNG"; image.save()
if given:
    shutil.copyfile(given, os.path.join(out, "normal.png"))

path = os.path.join(classic, "built", "models", "red", model_id + ".json")
model = json.load(open(path))
source = json.load(open(os.path.join(classic, "remake", "models", "red", model_id + ".json")))
old = {n["name"]: n for n in source["rig"]["nodes"]}
rest = 0  # where the node's parts stand in the rest pose's list, which holds all nodes' parts in order
for node in model["rig"]["nodes"]:
    count = len(node["parts"])
    if node["name"].endswith("_trs"):
        track = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for n in (node["name"], node["name"].replace("trs", "trx"))
                                for p in old[n]["parts"]])
        lo, hi = track.min(0), track.max(0)
        for k, part in enumerate(node["parts"]):
            p = np.array(part["positions"]).reshape(-1, 3)
            u = (PAD + (hi[0] - p[:, 0]) / (hi[0] - lo[0]) * (W - 2 * PAD)) / W
            v = (PAD + (hi[2] - p[:, 2]) / (hi[2] - lo[2]) * (H - 2 * PAD)) / H
            uvs = np.round(np.stack([u, v], 1), 6).ravel().tolist()
            for q in (part, model["parts"][rest + k]):
                q.update(texture="", diffuse=[1, 1, 1, 1], ambient=[1, 1, 1], emissive=[0, 0, 0], uvs=uvs,
                         maps={m: f"meshy/textures/{name}/{m}.png" for m in ("albedo", "normal", "orm")})
        top = track[track[:, 2].argmax()]
        print(f"{node['name']}: {count} part(s), highest point {(hi[0] - top[0]) / (hi[0] - lo[0]):.2f} from the front")
    rest += count
assert rest == len(model["parts"]), "the rest pose does not hold the nodes' parts in order; run belt_overhauled.py first"
json.dump(model, open(path, "w"), separators=(",", ":"))
print("written", path)
