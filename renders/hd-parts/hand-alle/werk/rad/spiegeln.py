"""Four original views mirrored for Meshy (it sees the left-handed mesh mirrored): spiegeln.py -- <folder with sheet-1..4> <bau>"""
import bpy, sys, numpy as np
a, b = sys.argv[-2:]
for k, n in enumerate(("vorn", "seite", "hinten", "schraeg")):
    i = bpy.data.images.load(f"{a}/sheet-{k + 1}.png"); w, h = i.size; p = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(p); p = p.reshape(h, w, 4)[:, ::-1]; j = bpy.data.images.new(n, w, h); j.pixels.foreach_set(p.ravel()); j.filepath_raw = f"{b}/v-{n}.png"; j.file_format = "PNG"; j.save(); print("RESULT", n, w, h)
