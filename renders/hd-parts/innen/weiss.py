"""the kit's lamps give white light (the shader takes amber for a race's own lamp colour, white stays white): blender -P weiss.py -- <texture> <bau folder>"""
import bpy, sys, numpy as np
tex, bau, *ab = sys.argv[sys.argv.index("--") + 1:]; T = f"C:/Projekte/machines/classic/meshy/textures/{tex}/"; z = np.load(bau + "/karten.npz"); I = z["id"]; w = I == 6; w = w & (z["p"][..., 2] > float(ab[0])) if ab else w; g = w.copy()
for _ in range(3): g = g | np.roll(g, 1, 0) | np.roll(g, -1, 0) | np.roll(g, 1, 1) | np.roll(g, -1, 1)
rand = g & (I < 0) | w
for f, c in (("emission.png", (.84, .95, 1.)), ("fest.png", (.55, .60, .63)), ("albedo.jpg", (.55, .60, .63))):
    im = bpy.data.images.load(T + f); s = im.size[0]; a = np.empty(s * s * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(s, s, 4); m = np.kron(rand, np.ones((s // I.shape[0],) * 2, bool)) if s > I.shape[0] else rand[::I.shape[0] // s, ::I.shape[0] // s]; v = a[..., :3].max(-1)[m]
    a[m, :3] = np.array(c, np.float32) * ((v / max(v.max(), 1e-3))[:, None] if f == "emission.png" else 1); im.pixels.foreach_set(a.ravel()); im.filepath_raw = T + f; im.file_format = "PNG" if f[-3:] == "png" else "JPEG"; im.save(quality=93)
print("RESULT white lamps", int(w.sum()), "texels")
