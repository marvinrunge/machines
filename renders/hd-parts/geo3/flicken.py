"""blender -b --factory-startup -P flicken.py: local repairs between the drawings (all share the template's four cameras)."""
import bpy, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/"; S = 2048 / 1932
def load(p):
    i = bpy.data.images.load(W + p); w, h = i.size; return np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy()
def save(a, p):
    h, w = a.shape[:2]; i = bpy.data.images.new("o", w, h); i.pixels.foreach_set(a[::-1].astype(np.float32).ravel()); i.filepath_raw = W + p; i.file_format = "PNG"; i.save()
def poly(a, pts):
    h, w = a.shape[:2]; y, x = np.mgrid[:h, :w]; m = np.zeros((h, w), bool); P = [(px * S, py * S) for px, py in pts]
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        if y0 != y1: m ^= ((y < y0) != (y < y1)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return m
def paste(a, b, *polys):
    for p in polys: m = poly(a, p); a[m] = b[m]
rect = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
# Spy 3 A: the mounting block of b-1 on the first, crisper drawing
a, b = load("spy3/a-1.png"), load("spy3/b-1.png")
paste(a, b, [(384, 457), (580, 432), (662, 375), (705, 401), (701, 567), (425, 657), (387, 627)], rect(282, 1316, 581, 1482), [(1591, 1283), (1666, 1283), (1666, 1489), (1602, 1489)]); save(a, "spy3/a-3.png")
# Spy 3 B: b-2 has the forms, b-1 the painted shading; where both have the same colour the shading comes back
a, b = load("spy3/b-2.png"), load("spy3/b-1.png"); d = np.abs(a[..., :3] - b[..., :3]).max(-1); w = .75 * np.exp(-(d / .3) ** 2)[..., None]; a[..., :3] = a[..., :3] * (1 - w) + b[..., :3] * w; save(a, "spy3/b-3.png")
# Spy 5 A: the block of b-1
a, b = load("spy5/a-1.png"), load("spy5/b-1.png")
paste(a, b, [(380, 384), (712, 292), (709, 508), (379, 614)], [(313, 348), (440, 338), (580, 300), (686, 281), (713, 293), (709, 505), (380, 616), (368, 500)], rect(243, 1236, 613, 1455), [(1537, 1194), (1660, 1194), (1660, 1456), (1638, 1456), (1625, 1340)]); save(a, "spy5/a-2.png")
# Geo 3 A: the stray drum behind the back (side view only)
a = load("geo3/a-1.png"); m = poly(a, [(1185, 1440), (1240, 1449), (1269, 1449), (1257, 1625), (1185, 1625)]); a[m] = 1; save(a, "geo3/a-2.png")
