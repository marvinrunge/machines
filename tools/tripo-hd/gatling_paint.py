"""The Gatling's barrels painted all round alike, and its maps (after gatling_built.py and repaint_views.py lay): the
quarter of a barrel seen squarely from above or below goes round it four times, every other time mirrored, so that its
flutes meet and the sides no view saw have them too; the occlusion of the base comes back over it. Then the relief is
read off the picture.
    blender -b --factory-startup --python-exit-code 1 -P gatling_paint.py -- <laid albedo> <base.png> <repaint.png> <texture folder>"""
import os, sys
import bpy
import numpy as np

laid, base, repaint, folder = sys.argv[sys.argv.index("--") + 1:]
CANVAS, CELL, RING = 4.1, 1600, 0.3535
PROFILE = [(1.095, 0.168), (1.18, 0.150), (2.02, 0.150), (2.035, 0.168), (2.20, 0.168), (2.222, 0.152)]  # gatling_built.py's barrel
MIDDLE, SCALE = (0.726 + 2.222) / 2, CELL * 0.9 / (2.222 - 0.726)


def load(path):
    image = bpy.data.images.load(os.path.abspath(path))
    w, h = image.size
    return np.array(image.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy()


def save(name, px):
    h, w = px.shape[:2]
    image = bpy.data.images.new(name, w, h)
    image.pixels[:] = np.dstack([px[::-1], np.ones((h, w), np.float32)]).astype(np.float32).ravel()
    image.filepath_raw = os.path.join(os.path.abspath(folder), name + ".jpg")
    image.file_format = "JPEG"
    image.save(quality=94)


def sample(px, x, y):
    x, y = np.clip(x - 0.5, 0, px.shape[1] - 1.001), np.clip(y - 0.5, 0, px.shape[0] - 1.001)
    i, j = x.astype(int), y.astype(int)
    fx, fy = (x - i)[..., None], (y - j)[..., None]
    return (px[j, i] * (1 - fx) + px[j, i + 1] * fx) * (1 - fy) + (px[j + 1, i] * (1 - fx) + px[j + 1, i + 1] * fx) * fy


albedo, ground, paint = load(laid), load(base), load(repaint)
size = albedo.shape[0]
unit = size / CANVAS
f = paint.shape[0] / (2 * CELL)
steps = np.cumsum([0] + [np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(PROFILE, PROFILE[1:])])
for k in range(6):
    u0, v0 = 0.02 + (k % 3) * 1.06, 0.02 + (k // 3) * 1.25
    x0, x1 = int(max(0, (u0 - 0.018) * unit)), int((u0 + 1.02 + 0.018) * unit)
    y0, y1 = int(max(0, (v0 - 0.018) * unit)), int((v0 + steps[-1] + 0.018) * unit)
    y, x = np.mgrid[y0:y1, x0:x1] + 0.5
    along = np.clip(y / unit - v0, 0.002, steps[-1] - 0.004)
    place = np.interp(along, steps, [p[0] for p in PROFILE])
    radius = np.interp(along, steps, [p[1] for p in PROFILE])
    angle = (x / unit - u0) / 1.02 * 360
    quarter = np.floor(angle / 90)
    within = angle - quarter * 90 - 45
    within = np.where(quarter % 2 == 0, within, -within)
    col, up = ((1, 1) if k % 2 else (2, -1))  # the cell from above, the one from below
    sx = CELL / 2 + radius * 0.985 * np.sin(np.radians(within)) * SCALE + (col - 1.5) * CELL
    sy = CELL * 1.5 - (place - MIDDLE) * up * SCALE
    colour = sample(paint, paint.shape[1] / 2 + sx * f, sy * f)
    shade = ground[y0:y1, x0:x1].mean(-1)
    bright = np.percentile(shade, 90, axis=1, keepdims=True)
    colour = colour * (1 + 0.35 * np.clip((0.3 - colour.mean(-1, keepdims=True)) / 0.2, 0, 1))  # the flutes readable on the dark steel
    albedo[y0:y1, x0:x1] = colour * np.clip(shade / np.maximum(bright, 1e-3), 0.15, 1)[..., None] ** 0.8
y, x = np.mgrid[0:size, 0:size] + 0.5
for k in range(6):  # the bores black right up to their edge, whatever the painted ones do
    off = np.hypot(x / unit - 3.38 - (k % 2) * 0.36, y / unit - 0.18 - (k // 2) * 0.36)
    ring = (off < 0.16) & (off >= 0.094)
    rim = albedo[(off < 0.14) & (off > 0.125)].mean(0)
    albedo[ring] = np.maximum(albedo[ring], rim * np.clip((off[ring] - 0.085) / 0.03, 0.35, 1)[:, None])
    albedo[off < 0.094] = 0.012
grey = albedo.mean(-1, keepdims=True)
albedo = albedo * 0.55 + grey * 0.45 * [1.0, 1.0, 1.01]  # neutral steel, a breath of rust and bluing left
albedo = np.where(grey > 0.45, albedo * (0.45 + (grey - 0.45) * 0.5) / np.maximum(grey, 1e-3), albedo).astype(np.float32)
save("albedo", albedo)
height = albedo.mean(-1)
for _ in range(2):
    height = (height * 2 + np.roll(height, 1, 0) + np.roll(height, -1, 0) + np.roll(height, 1, 1) + np.roll(height, -1, 1)) / 6
n = np.stack([(np.roll(height, 1, 1) - np.roll(height, -1, 1)) * 3, (np.roll(height, -1, 0) - np.roll(height, 1, 0)) * 3, np.ones_like(height)], -1)
save("normal", (n / np.linalg.norm(n, axis=-1, keepdims=True) * 0.5 + 0.5).astype(np.float32))
save("orm", np.stack([np.ones_like(height), np.clip(0.66 - 0.4 * height, 0.42, 0.66), np.full_like(height, 0.35)], -1))
print("maps in", folder)
