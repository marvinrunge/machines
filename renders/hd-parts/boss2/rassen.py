"""The Boss 2's slit eyes in the other races: the recolouring turns their yellow into the race's second colour, but the original
gives the blue one white eyes and the green one yellow ones. Colour map and glow of the torso, after race-recolour.ps1."""
import bpy, numpy as np
D = "C:/Projekte/machines/classic/meshy/textures/administrator-2-boss-torso/"
EYE = {"blue": (.80, .92, 1), "green": (1, .80, .12), "yellow": (1, .80, .12)}
def load(n):
    i = bpy.data.images.load(D + n); i.colorspace_settings.name = "Non-Color"; a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(i.size[1], i.size[0], 4)
def save(a, n):
    i = bpy.data.images.new(n, a.shape[1], a.shape[0]); i.colorspace_settings.name = "Non-Color"; i.pixels.foreach_set(a.ravel()); i.file_format = "PNG" if n.endswith("png") else "JPEG"; i.filepath_raw = D + n; i.save(quality=94)
em, red = load("emission.png"), load("albedo.jpg"); m = em[..., :3].max(2)
g = m.copy()  # the painted yellow rim round the glowing slit goes along
for _ in range(14): g = np.maximum.reduce([g, np.roll(g, 1, 0), np.roll(g, -1, 0), np.roll(g, 1, 1), np.roll(g, -1, 1)])
yellow = np.clip((red[..., 1] / np.maximum(red[..., 0], .01) - .6) / .15, 0, 1) * np.clip((red[..., 1] - red[..., 2] - .08) / .12, 0, 1); near = np.maximum(m, np.minimum(g, yellow))[..., None]
for race, c in EYE.items():
    c = np.array(c, np.float32); a = load(f"albedo-{race}.jpg"); lum = red[..., :3].max(2, keepdims=True); a[..., :3] = a[..., :3] * (1 - near) + near * lum * c
    e = em.copy(); e[..., :3] = m[..., None] * c; save(np.clip(a, 0, 1), f"albedo-{race}.jpg"); save(e, f"emission-{race}.png"); print("RESULT", race, int((near > .5).sum()))
# the soft seam between armour and yellow trim is orange in the red race and stays so in the others: beside a trim it takes the
# armour's hue on the yellow race and the trim's red on the blue and green one
def hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; hi, lo = a[..., :3].max(2), a[..., :3].min(2); c = np.maximum(hi - lo, 1e-5)
    h = np.where(hi == r, (g - b) / c % 6, np.where(hi == g, (b - r) / c + 2, (r - g) / c + 4)) * 60; return h, c / np.maximum(hi, 1e-3), hi, lo, c
for D in (D, D.replace("torso", "steel")):
    red = load("albedo.jpg"); h, s, v, _, _ = hsv(red); trim = ((h > 32) & (h < 72) & (s > .5) & (v > .4)).astype(float); near2 = trim.copy()
    for _ in range(16): near2 = np.maximum.reduce([near2, np.roll(near2, 1, 0), np.roll(near2, -1, 0), np.roll(near2, 1, 1), np.roll(near2, -1, 1)])
    eye = near[..., 0] if D.endswith("torso/") else np.zeros(red.shape[:2])
    for race, to in {"yellow": 53, "blue": 5, "green": 5}.items():
        a = load(f"albedo-{race}.jpg"); h, s, v, lo, c = hsv(a); m = (near2 > 0) & (eye < .02) & (((h > 8) & (h < 47)) | ((h > 350) if race == "yellow" else False)) & (s > .18); m = m.astype(float)
        m = np.clip((m + np.roll(m, 1, 0) + np.roll(m, -1, 0) + np.roll(m, 1, 1) + np.roll(m, -1, 1)) / 4, 0, 1)[..., None]
        new = np.stack([v, lo + c * to / 60, lo], -1); a[..., :3] = a[..., :3] * (1 - m) + new * m; save(np.clip(a, 0, 1), f"albedo-{race}.jpg"); print("RESULT seam", race, int((m > .5).sum()))
