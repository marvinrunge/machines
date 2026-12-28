"""zeig.py -- <out> <columns> <tile w> <tile h> <picture>[@x0,y0,x1,y1]...   pictures (own background cut away) or cuts from them (0..1 from the top left) side by side"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; c, W, H = int(a[1]), int(a[2]), int(a[3]); L = a[4:]; r = -(-len(L) // c); O = np.ones((r * H, c * W, 4), np.float32)
for k, f in enumerate(L):
    f, _, b = f.partition("@"); i = bpy.data.images.load(f); w, h = i.size; q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); q = q.reshape(h, w, 4)[::-1]
    d = np.abs(q[..., :3] - q[0, 0, :3]).max(2) > .03; y = np.flatnonzero(d.sum(1) > 3); x = np.flatnonzero(d.sum(0) > 3); q = q[y[0]:y[-1] + 1, x[0]:x[-1] + 1]
    if b: h, w = q.shape[:2]; x0, y0, x1, y1 = [float(v) for v in b.split(",")]; q = q[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    h, w = q.shape[:2]; j = bpy.data.images.new("q", w, h); j.pixels.foreach_set(q[::-1].ravel()); m = min((W - 16) / w, (H - 16) / h); w, h = int(w * m), int(h * m); j.scale(w, h); q = np.empty(w * h * 4, np.float32); j.pixels.foreach_get(q)
    y, x = (r - 1 - k // c) * H + (H - h) // 2, k % c * W + (W - w) // 2; O[y:y + h, x:x + w] = q.reshape(h, w, 4)
O[..., 3] = 1; j = bpy.data.images.new("o", c * W, r * H); j.pixels.foreach_set(O.ravel()); j.filepath_raw = a[0]; j.file_format = "PNG"; j.save()
