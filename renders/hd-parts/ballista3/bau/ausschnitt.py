# blender -b -P ausschnitt.py -- <out> <x0> <y0> <x1> <y1> <in> ...: the same window (pixels from top left) of each picture side by side, 3x larger
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; x0, y0, x1, y1 = map(int, a[1:5]); res = []
for f in a[5:]:
    i = bpy.data.images.load(f); w, h = i.size; q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); q = q.reshape(h, w, 4)[::-1]
    c = q[y0:y1, x0:x1]; c = np.repeat(np.repeat(c, 3, 0), 3, 1); res.append(c)
s = np.concatenate(res, 1)[::-1].copy(); j = bpy.data.images.new("s", s.shape[1], s.shape[0]); j.pixels.foreach_set(s.ravel()); j.filepath_raw = out; j.file_format = "PNG"; j.save()
