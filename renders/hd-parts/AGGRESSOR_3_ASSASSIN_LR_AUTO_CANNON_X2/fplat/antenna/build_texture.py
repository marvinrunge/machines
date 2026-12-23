"""The texture of the Reaper 3's two antennas, as close to the original as HD allows (user 2026-12-08 on the fins:
"Form ja, Textur nein, mehr an das Original anpassen"). The original drew each antenna with the strip of
models/texture4/mach_b.bmp under its UVs (0.152..0.494 x 0.893..0.998, v down: the row of dark rounded ribs in their
grey frame), tinted by its red diffuse. This takes the same strip from the HD set (classic/hd/models/texture4:
mach_b.png, _n, _r, _m) into the left three quarters of a 1024x256 atlas, tinted to the eye box's red, and a piece of
the steel drum of the same sheet, untinted and darkened to the gunmetal of the box's corners, into the right quarter for the fins' edge and
collar. Writes albedo.png, normal.png and orm.png (R 1, G roughness, B metal) to
classic/meshy/textures/aggressor-3-assassin-antenna/; race-recolour.ps1 -Only aggressor-3-assassin-antenna paints
the races, fin_spinners.py --original maps the fins onto it.
    blender -b --factory-startup --python-exit-code 1 -P build_texture.py"""
import os
import bpy
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
HD = os.path.join(ROOT, "classic", "hd", "models", "texture4")
OUT = os.path.join(ROOT, "classic", "meshy", "textures", "aggressor-3-assassin-antenna")
RIBS = (0.152, 0.893, 0.494, 0.998)   # u0, v0, u1, v1 of the original's antenna UVs (v down)
STEEL = (0.53, 0.27, 0.72, 0.46)      # the steel drum beside it
TINT = np.array([1.30, 0.35, 0.34])   # grey 0.55 of the frame becomes the box's red (0.71, 0.19, 0.19)
W, H = 1024, 256
os.makedirs(OUT, exist_ok=True)


def crop(name, box, width):
    """<box> of the sheet (top-left origin) scaled to width x H, rows bottom-up as Blender keeps them."""
    image = bpy.data.images.load(os.path.join(HD, name))
    w, h = image.size
    px = np.array(image.pixels[:], dtype=np.float32).reshape(h, w, 4)
    part = px[h - int(box[3] * h):h - int(box[1] * h), int(box[0] * w):int(box[2] * w)]
    small = bpy.data.images.new("crop", part.shape[1], part.shape[0], alpha=True)
    small.pixels = part.ravel()
    small.scale(width, H)
    return np.array(small.pixels[:], dtype=np.float32).reshape(H, width, 4)


def save(name, rgb):
    image = bpy.data.images.new(name, W, H, alpha=False)
    if name != "albedo":  # before the pixels: changing it afterwards wipes them (both maps came out blank)
        image.colorspace_settings.name = "Non-Color"
    image.pixels = np.dstack([np.clip(rgb, 0, 1), np.ones((H, W))]).ravel()
    image.filepath_raw = os.path.join(OUT, name + ".png")
    image.file_format = "PNG"
    image.save()
    print("written", image.filepath_raw)


left, right = W * 3 // 4, W // 4
albedo = np.concatenate([crop("mach_b.png", RIBS, left)[..., :3] * TINT,
                         crop("mach_b.png", STEEL, right)[..., :3] * 0.45], axis=1)
normal = np.concatenate([crop("mach_b_n.png", RIBS, left)[..., :3], crop("mach_b_n.png", STEEL, right)[..., :3]], axis=1)
rough = np.concatenate([crop("mach_b_r.png", RIBS, left)[..., 0], crop("mach_b_r.png", STEEL, right)[..., 0]], axis=1)
# The strip is painted armour: the HD set marks nearly all of it as bare metal, which turned the antennas grey from
# the side (it mirrored the sky); only a trace of it is kept.
metal = np.concatenate([crop("mach_b_m.png", RIBS, left)[..., 0] * 0.15, crop("mach_b_m.png", STEEL, right)[..., 0]], axis=1)
save("albedo", albedo)
save("normal", normal)
save("orm", np.dstack([np.ones((H, W)), rough, metal]))
