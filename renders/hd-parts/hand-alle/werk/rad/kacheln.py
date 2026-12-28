"""Pictures of any size as equal tiles: kacheln.py -- <out.png> <columns> <tile px> <pictures>..."""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; c, s = int(a[1]), int(a[2]); L = a[3:]; r = -(-len(L) // c); O = np.ones((r * s, c * s, 4), np.float32)
for k, f in enumerate(L):
    i = bpy.data.images.load(f); w, h = i.size; m = s / max(w, h); i.scale(max(1, int(w * m)), max(1, int(h * m))); w, h = i.size; q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); y, x = (r - 1 - k // c) * s + (s - h) // 2, k % c * s + (s - w) // 2; O[y:y + h, x:x + w] = q.reshape(h, w, 4)
O[..., 3] = 1; j = bpy.data.images.new("o", c * s, r * s); j.pixels.foreach_set(O.ravel()); j.filepath_raw = a[0]; j.file_format = "PNG"; j.save()
