"""The belt's picture, thick blocks in two staggered rows as in the prototype -> classic/meshy/textures/tread-blocks (albedo, normal, orm). Same places as tread-plates: u 0-.5 the blocks, .5-.75 the edge, .75-1 the inside; a tile holds two links."""
import bpy, os, numpy as np
C = "C:/Projekte/machines/classic/meshy/textures/"; S = 1024; H = 512; rng = np.random.default_rng(4)
def load(k): i = bpy.data.images.load(C + "tread-plates/" + k + ".png"); i.colorspace_settings.name = "Non-Color"; a = np.empty(S * S * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(S, S, 4)[::-1, :, :3].copy()
def cloud(h, w, f, o=5):      # tiles in both ways
    r = 0; am = 1; t = 0
    for k in range(o):
        n = f * 2 ** k; g = rng.random((n, n)); y = np.arange(h) / h * n; x = np.arange(w) / w * n; i, j = y.astype(int), x.astype(int); a, b = y - i, x - j; a, b = (a * a * (3 - 2 * a))[:, None], (b * b * (3 - 2 * b))[None]
        r = r + am * ((g[i % n][:, j % n] * (1 - b) + g[i % n][:, (j + 1) % n] * b) * (1 - a) + (g[(i + 1) % n][:, j % n] * (1 - b) + g[(i + 1) % n][:, (j + 1) % n] * b) * a); t += am; am *= .55
    r /= t; return (r - r.min()) / (r.max() - r.min())
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
WID, LINK = 1.08, .38; y, x = np.mgrid[0:S, 0:H]; x = (x + .5) / H * WID; y = (y + .5) / S * 2 * LINK; row = (y // LINK).astype(int) % 2; v = y % LINK
split = WID / 2 + np.where(row == 0, .13, -.13); right = x > split; g = .017
d = np.minimum.reduce([v - g, LINK - g - v, np.where(right, x - split - g, x), np.where(right, WID - x, split - g - x)]); n1, n2, n3 = cloud(S, H, 3), cloud(S, H, 9), cloud(S, H, 30, 3)
h = ss(0, .040, d); lo = np.where(right, split + g, 0.); hi = np.where(right, WID, split - g); cx = np.where(right, hi - .085, lo + .085); bolt = np.hypot(x - cx, v - LINK / 2); grip = 1 - ss(.026, .036, bolt); piece = (row * 2 + right) / 3.
base = np.array([.330, .245, .190]); k = (.80 + .42 * n1 + .10 * (piece - .5))[..., None]; a = base * k; rust = ss(.55, .85, n2 * .6 + n1 * .4)[..., None]; a = a * (1 - rust * .5) + np.array([.36, .215, .125]) * rust * .5
rim = (1 - ss(.020, .058, d)) * ss(.010, .024, d); worn = np.clip(rim * ss(.30, .55, n2 * .6 + n3 * .4), 0, 1) + grip * .75 + ss(.80, .84, n2 * .7 + n3 * .3) * .6 * ss(.01, .03, d); worn = np.clip(worn, 0, 1)[..., None]; a = a * (1 - worn * .72) + np.array([.52, .48, .43]) * worn * .72
sand = (1 - ss(.0, .05, d)) * ss(.35, .8, n1); a = a * (1 - .25 * sand[..., None]) + np.array([.42, .32, .20]) * .25 * sand[..., None]; deep = (1 - ss(-.006, .008, d))[..., None]; a = a * (1 - deep * .90) + np.array([.022, .018, .015]) * deep * .90
Z = h * .030 + grip * .010 + .0012 * n3 + .001 * n2; dx = (np.roll(Z, -1, 1) - np.roll(Z, 1, 1)) / (2 * WID / H); dy = (np.roll(Z, -1, 0) - np.roll(Z, 1, 0)) / (4 * LINK / S); dx[:, [0, -1]] = 0; N = np.stack([-dx, dy, np.ones_like(dx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
orm = np.stack([.25 + .75 * h, np.clip(.60 + .18 * n2 - .22 * worn[..., 0] + .15 * deep[..., 0], 0, 1), .35 + .5 * worn[..., 0]], -1); T = C + "tread-blocks/"; os.makedirs(T, exist_ok=True)
for key, left in (("albedo", a), ("normal", N * .5 + .5), ("orm", orm)):
    r = load(key)[:, H:]; r = r * np.array([.85, .72, .60]) if key == "albedo" else r; o = np.ones((S, S, 4), np.float32); o[..., :3] = np.concatenate([np.clip(left, 0, 1), r], 1)[::-1]
    i = bpy.data.images.new(key, S, S); i.colorspace_settings.name = "sRGB" if key == "albedo" else "Non-Color"; i.pixels.foreach_set(o.ravel()); i.filepath_raw = T + key + ".png"; i.file_format = "PNG"; i.save()
print("RESULT belt written")
