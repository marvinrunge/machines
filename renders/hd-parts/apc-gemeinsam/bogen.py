"""blender -b -P bogen.py -- <out> <a.png b.png c.png d.png> : four views cut to their content, one common scale, in a 2048 square."""
import bpy, sys, numpy as np
o, *f = sys.argv[sys.argv.index("--") + 1:]; A = []
for p in f:
    i = bpy.data.images.load(p); w, h = i.size; a = np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1]; a = a[..., :3] * a[..., 3:] + 1 - a[..., 3:]
    ys, xs = np.where(a.min(-1) < .97); A.append((a, (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2, max(np.ptp(ys), np.ptp(xs)))); print(p[-22:], a.shape, ys.min(), ys.max(), xs.min(), xs.max())
s = max(x[3] for x in A) * 1.1; g = (np.arange(1024) + .5) / 1024 * s - s / 2; C = []; print("source pixels a cell", s)
for a, cy, cx, _ in A:
    Y, X = cy + g, cx + g; out = np.ones((1024, 1024, 3), np.float32); oy = (Y >= 0) & (Y < a.shape[0] - 1); ox = (X >= 0) & (X < a.shape[1] - 1); y, x = Y[oy], X[ox]; y0, x0 = y.astype(int), x.astype(int); fy, fx = (y - y0)[:, None, None], (x - x0)[None, :, None]
    S = lambda dy, dx: a[(y0 + dy)[:, None], (x0 + dx)[None]]
    out[np.ix_(oy, ox)] = (S(0, 0) * (1 - fx) + S(0, 1) * fx) * (1 - fy) + (S(1, 0) * (1 - fx) + S(1, 1) * fx) * fy; C.append(out)
T = np.concatenate([np.concatenate(C[:2], 1), np.concatenate(C[2:], 1)]); T = np.concatenate([T, np.ones_like(T[..., :1])], -1)
i = bpy.data.images.new("t", 2048, 2048); i.pixels.foreach_set(T[::-1].astype(np.float32).ravel()); i.filepath_raw = o; i.file_format = "PNG"; i.save()
