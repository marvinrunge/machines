"""Emission maps of the Boss 1 (the slit eyes; the inside of the light sting, which Meshy baked dark) and the antenna blade's picture
off the drawing. Run with Blender (-b -P) after backen.py."""
import bpy, os, numpy as np
R = "C:/Projekte/machines/"; W = R + "renders/hd-parts/boss/"; T = R + "classic/meshy/textures/administrator-1-boss-"


def save(q, path, size=None, colour=True):
    h, w = q.shape[:2]; a = np.ones((h, w, 4), np.float32); a[..., :3] = q; j = bpy.data.images.new("x", w, h); j.colorspace_settings.name = "sRGB" if colour else "Non-Color"
    j.pixels.foreach_set(a.ravel())
    if size: j.scale(*size)
    j.filepath_raw = path; j.file_format = "PNG" if path.endswith("png") else "JPEG"; j.save(quality=94)


def soft(m, n):
    for _ in range(n): m = (m + np.roll(m, 1, 0) + np.roll(m, -1, 0) + np.roll(m, 1, 1) + np.roll(m, -1, 1)) / 5
    return m


z = np.load(W + "rumpf-karten.npz"); c, p = z["c"], z["p"]
r, g, b = c[..., 0], c[..., 1], c[..., 2]
eye = (p[..., 0] > 2) & (g > .62) & (b < .45) & (r > .7) & (g / np.maximum(r, .01) > .74)
q = p[eye]; print("RESULT eye texels", eye.sum(), "at", np.percentile(q, [2, 50, 98], 0).round(2).tolist() if len(q) else None)
save(np.clip(soft(eye.astype(float), 2), 0, 1)[..., None] * np.array([1, .80, .12]), T + "torso/emission.png")
z = np.load(W + "licht-karten.npz"); c, p, w = z["c"], z["p"], z["w"]
rad = np.maximum(np.abs(p[..., 1]), np.abs(p[..., 2])); inward = -(p[..., 1] * w[..., 1] + p[..., 2] * w[..., 2]) / np.maximum(np.hypot(p[..., 1], p[..., 2]), .02)
floor = (w[..., 0] > .6) & (rad < .42) & (p[..., 0] < .3)
wall = (inward > .35) & (p[..., 0] < 1.0)
deep = np.clip((.75 - p[..., 0]) / 1.05, 0, 1); lum = c.max(2); rib = np.clip(lum / max(np.percentile(lum[wall], 80), .05), .25, 1.2)
e = np.clip(np.where(floor, 1.0, np.where(wall, .75 * deep ** 1.6 * rib, 0)), 0, 1); e = soft(e, 1)
print("RESULT floor", floor.sum(), "wall", wall.sum(), "x of floor", np.percentile(p[..., 0][floor], [5, 50, 95]) if floor.any() else None)
save(e[..., None] ** np.array([.7, 1.0, 2.2]) * np.array([1, .52, .10]), T + "light-sting/emission.png")
# the blade: the right one of the front view in b2.png (picture places as looked at, 1932 wide), a slanted box round it
i = bpy.data.images.load(W + "b2.png"); n = i.size[0]; a = np.empty(n * n * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(n, n, 4)[::-1]; f = n / 1932
x0, y0, x1, y1 = 572, 1078, 680, 1338; H, B = 512, 256
yy, xx = np.mgrid[:H, :B]; sx, sy = (x0 + (xx + .5) / B * (x1 - x0)) * f, (y0 + (yy + .5) / H * (y1 - y0)) * f
A, D, F = np.array([628., 1082]), np.array([674., 1093]), np.array([583., 1333])  # inner top, outer top, foot
# u across, v down the blade: a clean picture without the white ground
v = (yy + .5) / H; u = (xx + .5) / B; v_ = .02 + .90 * v; u_ = .06 + .88 * u
P = (A + (F - A) * v_[..., None]) * (1 - u_[..., None]) + (D + (F - D) * v_[..., None]) * u_[..., None]
q = a[np.clip((P[..., 1] * f).astype(int), 0, n - 1), np.clip((P[..., 0] * f).astype(int), 0, n - 1), :3]
os.makedirs(T + "blade", exist_ok=True); save(q[::-1], T + "blade/albedo.jpg"); one = lambda *k: np.tile(np.array(k, float), (64, 64, 1))
save(one(1, .75, .2), T + "blade/orm.jpg", colour=False); save(one(.5, .5, 1), T + "blade/normal.jpg", colour=False)
# Meshy painted the engine's red paler than the torso's: its red paint onto the torso's mean
import colorsys
def red(c): r, g, b = c[..., 0], c[..., 1], c[..., 2]; mx = c.max(2); s = (mx - c.min(2)) / np.maximum(mx, 1e-3); return np.clip((s - .3) / .2, 0, 1) * (r >= mx) * np.clip((mx - .3) / .2, 0, 1) * (g < .62 * r)
A, B_ = np.load(W + "triebwerk-karten.npz")["c"], np.load(W + "rumpf-karten.npz")["c"]
ma, mb = red(A), red(B_); a_, b_ = np.median(A[ma > .9], 0), np.median(B_[mb > .9], 0); print("RESULT red engine", a_.round(2), "torso", b_.round(2))
save(np.clip(A * (1 + ma[..., None] * (b_ / a_ - 1)), 0, 1), T + "engine/albedo.jpg")
# the light sting's chamber floor, as in the drawing: a hot square, round it ribbed walls that lose the light outwards
yy, xx = (np.mgrid[:256, :256] + .5) / 128 - 1; r = np.maximum(abs(xx), abs(yy)); t = np.where(abs(xx) > abs(yy), yy, xx) / np.maximum(r, .01)
wall = np.clip(1 - (r - .30) / .62, 0, 1) ** 1.5 * (.45 + .55 * (np.sin((r - .3) * 62) > -.25)); seam = 1 - .7 * (abs(abs(t) - 1) < .05); e = np.where(r < .30, 1.0, wall * .62 * seam)
os.makedirs(T + "core", exist_ok=True); save(e[..., None] ** np.array([.8, 1.15, 2.3]) * np.array([1, .50, .10]), T + "core/emission.png")
save(e[..., None] * np.array([.30, .10, .04]) + .02, T + "core/albedo.jpg"); save(one(1, .8, .1), T + "core/orm.jpg", colour=False); save(one(.5, .5, 1), T + "core/normal.jpg", colour=False)
