"""crop.py -- <out.png> <tile px> <picture:x0:y0:x1:y1 (0..1 from the top left)>...   in one row of two"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; s = int(a[1]); L = a[2:]; r = -(-len(L) // 2); O = np.ones((r * s, 2 * s, 4), np.float32)
for k, q in enumerate(L):
    f, x0, y0, x1, y1 = q.rsplit(":", 4); i = bpy.data.images.load(f); w, h = i.size; p = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(p); p = p.reshape(h, w, 4)[::-1][int(float(y0) * h):int(float(y1) * h), int(float(x0) * w):int(float(x1) * w)]
    h, w = p.shape[:2]; m = s / max(w, h); H, W = int(h * m), int(w * m); yy = (np.arange(H) / m).astype(int).clip(0, h - 1); xx = (np.arange(W) / m).astype(int).clip(0, w - 1); p = p[yy][:, xx]; O[k // 2 * s:k // 2 * s + H, k % 2 * s:k % 2 * s + W] = p
O[..., 3] = 1; j = bpy.data.images.new("o", 2 * s, r * s); j.pixels.foreach_set(O[::-1].ravel()); j.filepath_raw = a[0]; j.file_format = "PNG"; j.save()
