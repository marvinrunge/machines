"""The kit's own picture (four views in a row) cut into the views Meshy gets: vier.py -- <bau>"""
import bpy, sys, numpy as np
b = sys.argv[-1].rstrip("/") + "/"; i = bpy.data.images.load(b + "sicht.png"); w, h = i.size; p = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(p); p = p.reshape(h, w, 4)
for k, n in enumerate(("schraeg", "hinten", "vorn", "seite")):
    q = p[:, k * h:(k + 1) * h].copy(); q[q[..., :3].min(-1) > .87] = 1; m = q[..., :3].min(-1) < .87; y, x = np.where(m.any(1))[0], np.where(m.any(0))[0]; q = q[y[0]:y[-1] + 1, x[0]:x[-1] + 1]; s = int(max(q.shape[:2]) * 1.1); o = np.ones((s, s, 4), np.float32); t, l = (s - q.shape[0]) // 2, (s - q.shape[1]) // 2; o[t:t + q.shape[0], l:l + q.shape[1]] = q
    j = bpy.data.images.new(n, s, s); j.pixels.foreach_set(o.ravel()); j.filepath_raw = b + f"v-{n}.png"; j.file_format = "PNG"; j.save()
