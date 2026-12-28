"""linie.py -- <in> <out> ...   (Blender) a thin upright line through the middle of the feet; pairs of pictures"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
for f, o in zip(a[::2], a[1::2]):
    i = bpy.data.images.load(f); w, h = i.size; p = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(p); p = p.reshape(h, w, 4); m = (p[..., :3].min(-1) < .8) & (p[..., 3] > .5); r = np.where(m.any(1))[0][0]
    c = np.where(m[r:r + int(h * .015)].any(0))[0]; x = (c[0] + c[-1]) // 2; print("LINE", f[-20:], "feet", c[0], c[-1], "middle", x)
    for n, (u, v) in {"torso": (.60, .72), "pelvis": (.49, .53)}.items(): q = np.where(m[int(h * u):int(h * v)].any(0))[0]; print("LINE  ", n, q[0], q[-1], (q[0] + q[-1]) // 2 - x)
    p[int(h * .04):int(h * .93), x - 1:x + 2] = (.05, .35, .9, 1); p[..., 3] = 1; j = bpy.data.images.new("o", w, h); j.pixels.foreach_set(p.ravel()); j.filepath_raw = o; j.file_format = "PNG"; j.save()
