"""A second tread for the HD belts: broad steel plates joined by two lugs, after the Overhauled belt of the Grunt 3 and
its redraw (user 2026-12-16: an alternative belt texture like the picture). It takes the same place on a belt as
classic/meshy/textures/tread (tools/blender/tread_texture.py: u 0-0.5 the tread, 0.5-0.75 the edge, 0.75-1 the running
face), but a tile holds two plates instead of four links, so each is twice as long. The tread comes from a flat Gemini
picture of equal links stacked from top to bottom; one link, gap to gap, is cut out and repeated. Edge and running face
are the old tread's, each link drawn out between its joints.
    blender -b --factory-startup --python-exit-code 1 -P tread_plates.py -- <picture> <links in it> <classic> [<texture name>]
Writes classic/meshy/textures/<tread-plates>/ (albedo, normal, orm); a belt shows it once its maps name that folder."""
import os, sys
import bpy
import numpy as np

picture, links, classic, name = (sys.argv[sys.argv.index("--") + 1:] + ["tread-plates"])[:4]
links, SIZE = int(links), 1024
LINK = SIZE // 2


def load(path):
    image = bpy.data.images.load(os.path.abspath(path))
    if not path.endswith("albedo.png") and "tread" in path:
        image.colorspace_settings.name = "Non-Color"
    w, h = image.size
    return np.array(image.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy()


def resize(a, rows, cols):
    """The picture read at the given fractional rows and columns, averaged over a pixel's reach when it shrinks."""
    def along(a, at):
        step = max(1, int(round(abs(at[1] - at[0]))))
        total = 0
        for k in range(step):
            q = np.clip(at + (k + 0.5) / step * abs(at[1] - at[0]) - 0.5 * abs(at[1] - at[0]) - 0.5, 0, len(a) - 1)
            i = np.floor(q).astype(int)
            f = (q - i)[:, None, None]
            total = total + a[i] * (1 - f) + a[np.minimum(i + 1, len(a) - 1)] * f
        return total / step
    return along(along(a, rows).transpose(1, 0, 2), cols).transpose(1, 0, 2)


art = load(picture)
grey = art.mean(-1)
h, w = grey.shape
# The links' exact length: the shift at which the picture matches itself best, near its share of the height.
guess = h / links
shifts = np.arange(int(guess * 0.93), int(guess * 1.07))
period = int(shifts[np.argmin([np.abs(grey[s:] - grey[:-s]).mean() for s in shifts])])
# The gap: the darkest rows in the picture's middle third (the lugs stand left and right of it), away from the rim.
row = np.convolve(grey[:, int(w * 0.35):int(w * 0.65)].mean(1), np.ones(25) / 25, "same")
gap = int(np.argmin(row[h // 8:h // 8 + period])) + h // 8
print(f"link {period} px of {h}, gap at {gap}")
if gap + period > h:
    gap -= period
link = art[gap:gap + period].copy()
fade = 24  # the first rows blend into what follows the last ones, so the repeat has no edge
more = art[gap + period:gap + period + fade]
t = np.linspace(0, 1, len(more))[:, None, None]
link[:len(more)] = more * (1 - t) + link[:len(more)] * t
link = link * 0.8 + link.mean(-1, keepdims=True) * 0.2  # the drawing's blue cast down
tread = resize(link, (np.arange(LINK) + 0.5) / LINK * period, (np.arange(SIZE // 2) + 0.5) / (SIZE // 2) * w)

old = {k: load(os.path.join(classic, "meshy", "textures", "tread", k + ".png")) for k in ("albedo", "normal", "orm")}
n = old["albedo"].shape[0]
one, joint = n / 4, n / 4 * 0.19
at = (np.arange(LINK) + 0.5) / LINK * 2 * one  # a plate is two old links long
rows = np.where(at < joint, at, np.where(at > 2 * one - joint, at - one, joint + (at - joint) * (one - 2 * joint) / (2 * one - 2 * joint)))
cols = n // 2 + (np.arange(SIZE // 2) + 0.5) * n / SIZE


def rest(key):
    i = np.clip(rows - 0.5, 0, n - 1); a = np.floor(i).astype(int); f = (i - a)[:, None, None]
    j = np.clip(cols - 0.5, 0, n - 1); b = np.floor(j).astype(int); g = (j - b)[None, :, None]
    b1, a1, p = np.minimum(b + 1, n - 1), np.minimum(a + 1, n - 1), old[key]
    return (p[a][:, b] * (1 - g) + p[a][:, b1] * g) * (1 - f) + (p[a1][:, b] * (1 - g) + p[a1][:, b1] * g) * f


light = tread.mean(-1)
# Height: the gap deep, the plates level (their worn patches are paint, not relief), the lugs a little above them.
height = np.minimum(light, 0.16) / 0.16 + 0.25 * np.clip(light - 0.16, 0, 0.3)
for _ in range(3):
    height = (height + np.roll(height, 1, 0) + np.roll(height, -1, 0) + np.roll(height, 1, 1) + np.roll(height, -1, 1)) / 5
bump = np.stack([-(np.roll(height, -1, 1) - np.roll(height, 1, 1)), np.roll(height, -1, 0) - np.roll(height, 1, 0), np.full_like(height, 0.35)], -1)
bump[:, [0, 1, -2, -1], 0] = 0
bump = bump / np.linalg.norm(bump, axis=-1, keepdims=True) * 0.5 + 0.5
worn = np.clip((light - 0.22) / 0.15, 0, 1)
orm = np.stack([np.clip(0.35 + light * 5, 0, 1), 0.68 - 0.24 * worn, 0.45 + 0.45 * worn], -1)
out = os.path.join(classic, "meshy", "textures", name)
os.makedirs(out, exist_ok=True)
for key, left in (("albedo", tread), ("normal", bump), ("orm", orm)):
    tile = np.tile(np.concatenate([left, rest(key)], 1), (2, 1, 1))
    image = bpy.data.images.new(key, SIZE, SIZE, alpha=False)
    if key != "albedo":
        image.colorspace_settings.name = "Non-Color"
    image.pixels[:] = np.concatenate([tile[::-1], np.ones((SIZE, SIZE, 1), np.float32)], -1).astype(np.float32).ravel()
    image.filepath_raw = os.path.abspath(os.path.join(out, key + ".png")); image.file_format = "PNG"; image.save()
print("written", out)
