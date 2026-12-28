"""The four views of a drawing (2x2 sheet: slanted, rear slanted | front, side) cut out and squared for Meshy.
blender -b -P ansichten.py -- <sheet.png> <bau> [x0,y0,x1,y1 of the sheet part, 0..1]   -> v-schraeg/-hinten/-vorn/-seite.png"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; i = bpy.data.images.load(a[0]); w, h = i.size; p = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(p); p = p.reshape(h, w, 4)[::-1]
if len(a) > 2: x0, y0, x1, y1 = map(float, a[2].split(",")); p = p[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]; h, w = p.shape[:2]
for n, (r, c) in dict(schraeg=(0, 0), hinten=(0, 1), vorn=(1, 0), seite=(1, 1)).items():
    q = p[r * h // 2:(r + 1) * h // 2, c * w // 2:(c + 1) * w // 2]; m = q[..., :3].min(-1) < .92; y = np.where(m.sum(1) > 2)[0]; x = np.where(m.sum(0) > 2)[0]; q = q[y[0]:y[-1] + 1, x[0]:x[-1] + 1]
    s = int(max(q.shape[:2]) * 1.1); o = np.ones((s, s, 4), np.float32); t, l = (s - q.shape[0]) // 2, (s - q.shape[1]) // 2; o[t:t + q.shape[0], l:l + q.shape[1]] = q; j = bpy.data.images.new(n, s, s); j.pixels.foreach_set(o[::-1].ravel()); j.filepath_raw = a[1].rstrip("/") + f"/v-{n}.png"; j.file_format = "PNG"; j.save()
