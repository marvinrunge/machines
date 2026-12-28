"""Four Studio pictures close together on one square sheet at one common scale: blender -b -P bogen.py -- <out> <size of crop> <4 pngs>"""
import bpy, sys, numpy as np
o, c, *f = sys.argv[sys.argv.index("--") + 1:]; c = int(c); A = []
for p in f:
    i = bpy.data.images.load(p); w, h = i.size; a = np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1]; a = a[..., :3] * a[..., 3:] + 1 - a[..., 3:]
    y, x = np.where(a.min(2) < .97); cy, cx = (y.min() + y.max()) // 2, (x.min() + x.max()) // 2; print("extent", np.ptp(x), np.ptp(y))
    b = np.pad(a, ((c, c), (c, c), (0, 0)), constant_values=1); A.append(b[cy + c - c // 2:cy + c + c // 2, cx + c - c // 2:cx + c + c // 2])
T = np.concatenate([np.concatenate(A[:2], 1), np.concatenate(A[2:], 1)]); h, w = T.shape[:2]
i = bpy.data.images.new("t", w, h); i.pixels.foreach_set(np.concatenate([T, np.ones((h, w, 1))], 2)[::-1].astype(np.float32).ravel()); i.scale(2048, 2048)
i.filepath_raw = o; i.file_format = "PNG"; i.save()
