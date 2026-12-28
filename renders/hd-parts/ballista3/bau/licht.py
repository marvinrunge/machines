"""Ballista 3: the hull's drawn yellow-orange light strips (front and rear faces) glow and get their colour back (Meshy washed them
pale), and the launcher's red is matched to the hull's. From the baked colour maps (backen.py), so it can run again.   blender -b -P licht.py"""
import bpy, numpy as np
R = "C:/Projekte/machines/"; W = R + "renders/hd-parts/ballista3/bau/"; T = R + "classic/meshy/textures/aggressor-3-ballista-"


def save(q, path, colour=True):
    n = q.shape[0]; a = np.ones((n, n, 4), np.float32); a[..., :3] = q; j = bpy.data.images.new("e", n, n)
    j.colorspace_settings.name = "sRGB" if colour else "Non-Color"; j.pixels.foreach_set(a.ravel()); j.filepath_raw = path
    j.file_format = "PNG" if path.endswith("png") else "JPEG"; j.save(quality=94)


def soft(m, k):
    for _ in range(k): m = np.maximum(m, (np.roll(m, 1, 0) + np.roll(m, -1, 0) + np.roll(m, 1, 1) + np.roll(m, -1, 1)) / 4 * .85)
    return m


def red(c):
    r, g, b = c[..., 0], c[..., 1], c[..., 2]; mx = c.max(2); s = (mx - c.min(2)) / np.maximum(mx, 1e-3)
    return np.clip((s - .3) / .2, 0, 1) * (r >= mx) * np.clip((mx - .3) / .2, 0, 1) * (g < .62 * r)


z = np.load(W + "rumpf-karten.npz"); c, p = z["c"], z["p"]; mx = c.max(2); mn = c.min(2); s = (mx - mn) / np.maximum(mx, 1e-3)
hue = np.where(mx == c[..., 0], (c[..., 1] - c[..., 2]) / np.maximum(mx - mn, 1e-3) * 60, 0)
m = ((hue > 28) & (hue < 60) & (s > .38) & (mx > .55) & (np.abs(p[..., 0]) > 1.2)).astype(float); m = soft(m, 2)
print("RESULT strip texels", (m > .5).sum())
lamp = np.array([1, .66, .18]); k = np.clip(m, 0, 1)[..., None]
save(c * (1 - k) + lamp * k, T + "hull/albedo.jpg"); save(k * lamp, T + "hull/emission.png")
mb = red(c); hull_red = np.median(c[mb > .9], 0)
L = np.load(W + "werfer-karten.npz")["c"]; ml = red(L); l_red = np.median(L[ml > .9], 0); print("RESULT red launcher", l_red.round(2), "hull", hull_red.round(2))
save(np.clip(L * (1 + ml[..., None] * (hull_red / l_red - 1)), 0, 1), T + "launcher/albedo.jpg")
