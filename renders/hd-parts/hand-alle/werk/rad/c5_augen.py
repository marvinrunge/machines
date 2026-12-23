"""The Commander 5's eye box in a copy of its own with the shade it shares with the head (c5augen/bau/weit.npy); the shared texture stays as it is."""
import bpy, numpy as np, os, shutil
T = "C:/Projekte/machines/renders/hd-parts/hand-alle/stufe/"; a, b = T + "administrator-5-commander-fplat/", T + "administrator-5-commander-hand-2-fplat/"; os.makedirs(b, exist_ok=True)
for q in ("normal", "orm"): shutil.copy(a + q + ".png", b)
for c in ("", "-blue", "-green", "-yellow"):
  i = bpy.data.images.load(a + "albedo" + c + (".jpg" if c else ".png")); w, h = i.size; p = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(p); p = p.reshape(h, w, 4)
  v = np.load("C:/Projekte/machines/renders/hd-parts/c5augen/bau/weit.npy"); n = v.shape[0]; v = v[np.arange(h) * n // h][:, np.arange(w) * n // w]; t = np.clip(v / .7, 0, 1); s = (.45 + .55 * t * t * (3 - 2 * t))[..., None]
  p[..., :3] *= s + (1 - s) * np.array([.10, .05, .0]); o = bpy.data.images.new("o", w, h); o.pixels.foreach_set(p.ravel()); o.filepath_raw = b + "albedo" + c + ".png"; o.file_format = "PNG"; o.save(); print("RESULT eye box", w, h, "mean shade", s.mean().round(2))
