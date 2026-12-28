"""Templates for Gemini: green (the original's second colour) becomes the red race's yellow-orange, the emblem discs become red armour.   blender -b -P farbe.py -- in out x,y,rx,ry ... (discs in pixels of the 4096 sheet)"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; i = bpy.data.images.load(a[0]); w, h = i.size
p = np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1]; r, g, b = p[..., 0].copy(), p[..., 1].copy(), p[..., 2].copy()
k = np.clip((g - np.maximum(r, b)) / np.maximum(g, .02) * 3, 0, 1)
for c, f in ((0, 1.25), (1, .74), (2, .08)): p[..., c] = p[..., c] * (1 - k) + np.minimum(1, g * f) * k
Y, X = np.mgrid[:h, :w]
for d in a[2:]:
    x, y, rx, ry = map(float, d.split(",")); m = ((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2 < 1
    ring = (((X - x) / rx) ** 2 + ((Y - y) / ry) ** 2 < 1.12) & ~m
    p[m, :3] = np.median(p[ring, :3], 0)
s = p[::2, ::2]; o = bpy.data.images.new("o", s.shape[1], s.shape[0]); o.pixels.foreach_set(s[::-1].astype(np.float32).ravel()); o.filepath_raw = a[1]; o.file_format = "PNG"; o.save()
