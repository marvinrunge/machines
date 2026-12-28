"""Pictures of the same height side by side, with a grey gap, as one JPEG.
    blender -b --factory-startup --python-exit-code 1 -P side_by_side.py -- <out.jpg> <a.png> <b.png> [...]"""
import sys
import bpy
import numpy as np
args = sys.argv[sys.argv.index("--") + 1:]
out, paths = args[0], args[1:]
rows = []
for p in paths:
    img = bpy.data.images.load(p)
    w, h = img.size
    rows.append(np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4))
gap = np.full((rows[0].shape[0], 24, 4), 0.6, dtype=np.float32); gap[..., 3] = 1
parts = []
for k, r in enumerate(rows):
    parts += ([gap] if k else []) + [r]
a = np.concatenate(parts, axis=1)
h, w = a.shape[:2]
res = bpy.data.images.new("out", w, h)
res.pixels[:] = a.ravel()
res.filepath_raw = out
res.file_format = "JPEG"
bpy.context.scene.render.image_settings.quality = 88
res.save()
print("written", out, w, h)
