"""crop.py -- <out> <tile px> <picture>:x0:y0:x1:y1 ... : cuttings side by side, corners as parts of the picture from the top left"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; s = int(a[1]); O = []
B = "C:/Projekte/machines/renders/hd-parts/rad/bild/"
for q in a[2:]:
    f, *c = q.split(":"); x0, y0, x1, y1 = map(float, c); i = bpy.data.images.load(B + f + ".png"); w, h = i.size; p = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(p); p = p.reshape(h, w, 4)[::-1][int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    n, m = p.shape[:2]; k = s / max(n, m); yy = np.clip((np.arange(s) / k).astype(int), 0, n - 1); xx = np.clip((np.arange(s) / k).astype(int), 0, m - 1); O.append(p[yy][:, xx])
x = np.concatenate(O, 1)[::-1]; x[..., 3] = 1; j = bpy.data.images.new("o", x.shape[1], s); j.pixels.foreach_set(x.ravel()); j.filepath_raw = B + a[0] + ".png"; j.file_format = "PNG"; j.save()
