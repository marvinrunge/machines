"""Meshy painted the back blade of the hover pod onto the pod's back panel (a black and yellow smear in the middle of
its colour map). The blade is now a plate of its own (flaps.py), so the panel is painted over with the pod's own worn
red, taken from a clean red panel of the same map and tiled mirrored, with a dark seam round it; the notch the smear
cut into the orange band above is filled from the band beside it. Writes a copy, the shared map stays as it is.
    blender -b --python-exit-code 1 -P fix_back.py -- <albedo.jpg in> <albedo.png out>"""
import sys
import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
im = bpy.data.images.load(a[0])
w, h = im.size
px = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1].copy()  # top row first

# the clean red patch (x 100..260, y 800..1000) tiled mirrored
patch = px[800:1000, 100:260].copy()
row = np.concatenate([patch, patch[:, ::-1], patch, patch[:, ::-1]], 1)
tile = np.concatenate([row, row[::-1], row], 0)

# the panel, a quad in pixels (x, y): top left, top right, bottom right, bottom left
X0, Y0 = 760, 880
quad = np.array([(60, 90), (462, 130), (445, 425), (62, 448)], np.float32) + (X0, Y0)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)


def inside(q, grow=0.0):
    m = np.ones((h, w), bool)
    c = q.mean(0)
    for k in range(4):
        p, r = q[k], q[(k + 1) % 4]
        n = np.array([r[1] - p[1], -(r[0] - p[0])])
        n /= np.linalg.norm(n)
        if n @ (c - p) < 0:
            n = -n
        m &= ((xx - p[0]) * n[0] + (yy - p[1]) * n[1]) >= -grow
    return m


box_y0, box_x0 = int(quad[:, 1].min()), int(quad[:, 0].min())
fill = np.zeros_like(px)
th, tw = tile.shape[:2]
fill[box_y0:box_y0 + th, box_x0:box_x0 + tw] = tile[:h - box_y0, :w - box_x0]
panel = inside(quad)
seam = inside(quad, 3.0) & ~inside(quad, -3.0)
px[panel] = fill[panel]
px[seam, :3] *= 0.35

# the notch in the orange band above
# bridged row by row between the band left and right of it
L, R = 945, 1050
for y in range(912, 980):
    t = np.linspace(0, 1, R - L)[:, None]
    px[y, L:R] = px[y, L - 1] * (1 - t) + px[y, R] * t

out = bpy.data.images.new("albedo", w, h, alpha=False)
out.pixels = np.ascontiguousarray(px[::-1]).ravel()
out.filepath_raw = a[1]
out.file_format = "PNG"
out.save()
print("wrote", a[1])
