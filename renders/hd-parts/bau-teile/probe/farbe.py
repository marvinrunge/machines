"""the mean colour of a strip of a picture: farbe.py -- <png> x0,y0,x1,y1 ... (pixels from the top left)"""
import bpy, sys, numpy as np
f, *q = sys.argv[sys.argv.index("--") + 1:]; i = bpy.data.images.load(f); a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(i.size[1], i.size[0], 4)[::-1, :, :3]
for s in q: x0, y0, x1, y1 = map(int, s.split(",")); v = a[y0:y1, x0:x1].reshape(-1, 3); v = v[(v[:, 0] - v[:, 2]) > .25]; print("RESULT", s, np.median(v, 0).round(3), len(v))
