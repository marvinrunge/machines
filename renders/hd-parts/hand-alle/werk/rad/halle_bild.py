"""The showroom pictures cut to the machine and put together, two rows: halle_bild.py -- <out> <columns> <png:x0:y0:x1:y1>... (y from the top)"""
import bpy, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; W, H = 640, 860; T = []
for a in A[2:]:
    f, *b = a.rsplit(":", 4); x0, y0, x1, y1 = map(int, b); i = bpy.data.images.load(f); w, h = i.size; q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); q = q.reshape(h, w, 4)[::-1][y0:y1, x0:x1]
    n = bpy.data.images.new("c", x1 - x0, y1 - y0); n.pixels.foreach_set(q[::-1].ravel()); k = min(W / (x1 - x0), H / (y1 - y0)); s = (int((x1 - x0) * k), int((y1 - y0) * k)); n.scale(*s); q = np.empty(s[0] * s[1] * 4, np.float32); n.pixels.foreach_get(q); q = q.reshape(s[1], s[0], 4)[::-1]
    c = np.ones((H, W, 4), np.float32); y, x = (H - s[1]) // 2, (W - s[0]) // 2; c[y:y + s[1], x:x + s[0]] = q; T.append(c)
c = int(A[1])
while len(T) % c: T.append(np.ones((H, W, 4), np.float32))
o = np.concatenate([np.concatenate(T[k:k + c], 1) for k in range(0, len(T), c)], 0); n = bpy.data.images.new("o", o.shape[1], o.shape[0]); n.pixels.foreach_set(o[::-1].ravel()); n.filepath_raw = A[0]; n.file_format = "PNG"; n.save(); print("RESULT", o.shape)
