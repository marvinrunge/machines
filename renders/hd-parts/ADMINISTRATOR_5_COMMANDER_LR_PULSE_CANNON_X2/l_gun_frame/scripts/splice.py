"""Splices rows of one sheet into another inside a rectangle (columns x0:x1), rows counted from the top, on 2048 px.
    blender -b --factory-startup --python-exit-code 1 -P splice.py -- <base.png> <donor.png> <out.png> x0:x1 y0:y1 [y0:y1 ...]
Rows y0:y1 inside x0:x1 come from <donor>, the rest from <base>."""
import sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
base_p, donor_p, out = args[:3]
x0, x1 = (int(v) for v in args[3].split(":"))


def load(p):
    img = bpy.data.images.load(p)
    w, h = img.size
    return img, np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1].copy()


base, a = load(base_p)
_, b = load(donor_p)
assert a.shape == b.shape, (a.shape, b.shape)
for band in args[4:]:
    y0, y1 = (int(v) for v in band.split(":"))
    a[y0:y1, x0:x1] = b[y0:y1, x0:x1]
base.pixels[:] = a[::-1].ravel()
base.filepath_raw = out
base.file_format = "PNG"
base.save()
print("written", out)
