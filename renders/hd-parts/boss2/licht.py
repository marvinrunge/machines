"""Boss 2: the slit eyes' emission, both engines' red matched to the torso's, and the steel sheet (material.png) for clamps and collars.
blender -b -P licht.py, after backen.py"""
import bpy, os, numpy as np
R = "C:/Projekte/machines/"; W = R + "renders/hd-parts/boss2/"; T = R + "classic/meshy/textures/administrator-2-boss-"


def save(q, path, size=None, colour=True):
    h, w = q.shape[:2]; a = np.ones((h, w, 4), np.float32); a[..., :3] = q; j = bpy.data.images.new("x", w, h); j.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    j.pixels.foreach_set(a.ravel())
    if size: j.scale(*size)
    j.filepath_raw = path; j.file_format = "PNG" if path.endswith("png") else "JPEG"; j.save(quality=94)


def soft(m, n):
    for _ in range(n): m = (m + np.roll(m, 1, 0) + np.roll(m, -1, 0) + np.roll(m, 1, 1) + np.roll(m, -1, 1)) / 5
    return m


def red(c):
    r, g, b = c[..., 0], c[..., 1], c[..., 2]; mx = c.max(2); s = (mx - c.min(2)) / np.maximum(mx, 1e-3)
    return np.clip((s - .3) / .2, 0, 1) * (r >= mx) * np.clip((mx - .3) / .2, 0, 1) * (g < .62 * r)


z = np.load(W + "rumpf2-karten.npz"); c, p = z["c"], z["p"]; r, g, b = c[..., 0], c[..., 1], c[..., 2]
eye = (p[..., 0] > 3.2) & (p[..., 2] < -.3) & (g > .6) & (b < .45) & (r > .7) & (g / np.maximum(r, .01) > .74); q = p[eye]
print("RESULT eye texels", eye.sum(), np.percentile(q, [2, 50, 98], 0).round(2).tolist() if len(q) else None)
save(np.clip(soft(eye.astype(float), 2), 0, 1)[..., None] * np.array([1, .80, .12]), T + "torso/emission.png")
mb = red(c); b_ = np.median(c[mb > .9], 0)
for n, t in (("gross", "engine"), ("klein", "engine-small")):
    A = np.load(W + n + "-karten.npz")["c"]; ma = red(A); a_ = np.median(A[ma > .9], 0); print("RESULT red", t, a_.round(2), "torso", b_.round(2))
    save(np.clip(A * (1 + ma[..., None] * (b_ / a_ - 1)), 0, 1), T + t + "/albedo.jpg")
i = bpy.data.images.load(W + "material.png"); n = i.size[0]; a = np.empty(n * n * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(n, n, 4)[..., :3]
os.makedirs(T + "steel", exist_ok=True); save(a, T + "steel/albedo.jpg", (1024, 1024)); one = lambda *k: np.tile(np.array(k, float), (64, 64, 1))
save(one(1, .75, .25), T + "steel/orm.jpg", colour=False); save(one(.5, .5, 1), T + "steel/normal.jpg", colour=False)
