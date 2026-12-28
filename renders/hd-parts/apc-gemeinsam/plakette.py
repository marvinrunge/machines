"""blender -b -P plakette.py : the painted emblems leave the templates (coordinates in the 2048 sheet)."""
import bpy, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/"
def load(p): i = bpy.data.images.load(p); w, h = i.size; return np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy()
def save(a, p): i = bpy.data.images.new("o", a.shape[1], a.shape[0]); i.pixels.foreach_set(a[::-1].astype(np.float32).ravel()); i.filepath_raw = p; i.file_format = "PNG"; i.save()
Y, X = np.mgrid[:2048, :2048]
a = load(W + "apc2/nackt.png")
for cx, cy, rx, ry, t in ((517, 397, 42, 56, -.55), (505, 1362, 66, 36, 0)):  # oval on the roof
    u, v = X - cx, Y - cy; d = np.hypot((u * np.cos(t) + v * np.sin(t)) / rx, (-u * np.sin(t) + v * np.cos(t)) / ry); ring = (d > 1.1) & (d < 1.3)& (Y > 1331 * (cy > 1000)); k = (np.clip((1.1 - d) / .08, 0, 1) * (Y > 1331 * (cy > 1000)))[..., None]
    a[..., :3] = a[..., :3] * (1 - k) + np.median(a[ring][:, :3], 0) * k
save(a, W + "apc2/vorlage.png")
a = load(W + "apc4/nackt.png"); q = [(1628, 585), (1732, 553), (1732, 601), (1628, 635)]; m = np.ones(X.shape, bool)  # plaque on the rear wall
for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1]): m &= (x1 - x0) * (Y - y0) - (y1 - y0) * (X - x0) >= 0
a[m, :3] = (.42, .05, .05); save(a, W + "apc4/vorlage.png")
save(load(W + "apc5/nackt.png"), W + "apc5/vorlage.png")
