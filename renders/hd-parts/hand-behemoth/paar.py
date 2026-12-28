"""paar.py: the Titan beside the Behemoth 5 in one common scale (both pictures come from the same Studio camera), and the reference as a PNG (Blender)"""
import bpy, numpy as np
B = "C:/Projekte/machines/renders/hd-parts/rad/bild/"
def rd(f): i = bpy.data.images.load(f); w, h = i.size; q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); return q.reshape(h, w, 4)[::-1]
def wr(q, f): h, w = q.shape[:2]; j = bpy.data.images.new("o", w, h); j.pixels.foreach_set(q[::-1].astype(np.float32).ravel()); j.filepath_raw = f; j.file_format = "PNG"; j.save()
wr(rd("C:/Projekte/machines/renders/wired-proto/cmp/titan-v4.jpg"), B + "hand-titan-ref.png")
P = []
for f in ("hand-titan-a-90_5", "hand-behemoth-5-a-90_5"):
    q = rd(B + f + ".png"); d = np.abs(q[..., :3] - q[0, 0, :3]).max(2) > .03; y = np.flatnonzero(d.sum(1) > 3); x = np.flatnonzero(d.sum(0) > 3); P.append(q[y[0]:y[-1] + 1, x[0]:x[-1] + 1]); print("RESULT", f, "size", P[-1].shape[:2])
h = max(p.shape[0] for p in P); g = 70; O = np.ones((h, sum(p.shape[1] for p in P) + g, 4), np.float32); at = 0
for p in P: O[h - p.shape[0]:, at:at + p.shape[1]] = p; at += p.shape[1] + g
wr(O, B + "hand-titan-paar.png")
