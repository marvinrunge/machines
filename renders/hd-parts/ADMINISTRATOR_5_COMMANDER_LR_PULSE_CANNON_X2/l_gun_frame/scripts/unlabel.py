"""Whitens horizontal bands of a sheet (labels Gemini wrote under the views), rows counted from the top.
    blender -b --factory-startup --python-exit-code 1 -P unlabel.py -- <in.png> <out.png> <top:bottom> [...]"""
import sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
src, out, bands = args[0], args[1], args[2:]
img = bpy.data.images.load(src)
w, h = img.size
px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]  # top row first
for band in bands:
    a, b = (int(v) for v in band.split(":"))
    a, b = int(a * h / 2048), int(b * h / 2048)
    px[a:b, :, :3] = 1.0
    px[a:b, :, 3] = 1.0
img.pixels[:] = px[::-1].ravel()
img.filepath_raw = out
img.file_format = "PNG"
img.save()
print("written", out, w, h)
