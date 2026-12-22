"""The service's colours as they came, only the grooves darkened: rein.py -- <bau> <kit texture> <new texture>"""
import bpy, sys, os, shutil, numpy as np
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad"); import baukasten as B
b, a, n = sys.argv[sys.argv.index("--") + 1:]; R = B.ROOT + "classic/meshy/textures/"; os.makedirs(R + n, exist_ok=True); f = np.load(b + "/fremd.npz"); z = np.load(b + "/karten.npz"); ok = z["id"] >= 0; ao = z["ao"].astype(np.float32); c = B.fill(f["base_color"].astype(np.float32) * (.6 + .4 * ao)[..., None], ok); rm = B.fill(np.stack([ao, np.clip(f["roughness"].astype(np.float32), .72, 1), f["metallic"].astype(np.float32) * .2], -1), ok); s = c.shape[0]; g = c.mean(-1, keepdims=True); c = .062 + .86 * (g + (c - g) * .82)      # the deepest black lifted, colours calmed
for q, k, col in ((c, "albedo", 1), (rm, "orm", 0)):
    o = np.ones((s, s, 4), np.float32); o[..., :3] = np.clip(q, 0, 1); j = bpy.data.images.new(k, s, s); j.colorspace_settings.name = "sRGB" if col else "Non-Color"; j.pixels.foreach_set(o.ravel()); j.filepath_raw = R + n + "/" + k + ".jpg"; j.file_format = "JPEG"; j.save(quality=93)
for k in ("normal.jpg", "emission.png"): shutil.copy(R + a + "/" + k, R + n + "/" + k)
