"""blender -P blatt.py -- <out.png> <columns> <tile px> <picture>=<label>...   labelled sheet; every picture is cut to its machine and fitted into its tile, a leading + keeps the scale of the picture before it"""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; B = "C:/Projekte/machines/renders/hd-parts/rad/bild/"; n, s = int(a[1]), int(a[2]); L = 70; T = []; last = None


def load(f): i = bpy.data.images.load(f); w, h = i.size; q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); bpy.data.images.remove(i); q = q.reshape(h, w, 4); return q[..., :3] * q[..., 3:] + (1 - q[..., 3:])


def scale(q, m):
    h, w = q.shape[:2]; k = max(1, int(np.floor(1 / m))); q = q[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k, 3).mean((1, 3)); m *= k; h, w = q.shape[:2]; H, W = int(h * m), int(w * m)
    y = np.clip((np.arange(H) + .5) / m - .5, 0, h - 1.001); x = np.clip((np.arange(W) + .5) / m - .5, 0, w - 1.001); i, j = y.astype(int), x.astype(int); u, v = (y - i)[:, None, None], (x - j)[None, :, None]; i1, j1 = np.minimum(i + 1, h - 1), np.minimum(j + 1, w - 1)
    return (q[i][:, j] * (1 - v) + q[i][:, j1] * v) * (1 - u) + (q[i1][:, j] * (1 - v) + q[i1][:, j1] * v) * u


for c in a[3:]:
    f, t = c.split("="); f, _, cut = f.partition("@"); keep = f[0] == "+"; q = load(f.lstrip("+") if ":" in f else B + f.lstrip("+") + ".png"); z = [float(v) for v in cut.split(",")] if cut else (0, 0, 1, 1); H0, W0 = q.shape[:2]; q = q[int((1 - z[3]) * H0):int((1 - z[1]) * H0), int(z[0] * W0):int(z[2] * W0)]; b = q.min(-1) < .93; y, x = np.where(b.sum(1) > 3)[0], np.where(b.sum(0) > 3)[0]; q = q[y[0]:y[-1] + 1, x[0]:x[-1] + 1]
    m = last if keep else min((s - 40) / q.shape[1], (s - 40) / q.shape[0]); last = m; q = scale(q, m); T.append((q, t.replace("_", " ")))
r = (len(T) + n - 1) // n; O = np.ones((r * (s + L), n * s, 3), np.float32); sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = "BLENDER_WORKBENCH"; d = sc.display.shading; d.light = "FLAT"; d.color_type = "SINGLE"; d.single_color = (.05, .05, .05)
sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"; ca = bpy.data.cameras.new("c"); ca.type = "ORTHO"; ca.ortho_scale = s; co = bpy.data.objects.new("c", ca); co.location = (0, 0, 5); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = s, L
for k, (q, t) in enumerate(T):
    c, w = k % n, k // n; y0 = (r - 1 - w) * (s + L); h, b = q.shape[:2]; O[y0 + (s - h) // 2:, c * s + (s - b) // 2:][:h, :b] = q
    u = bpy.data.curves.new("t", "FONT"); u.body = t; u.size = 38; u.align_x = u.align_y = "CENTER"; o = bpy.data.objects.new("t", u); sc.collection.objects.link(o); bpy.context.view_layer.update()
    if o.dimensions.x > s - 20: u.size *= (s - 20) / o.dimensions.x
    sc.render.filepath = a[0] + ".kopf.png"; bpy.ops.render.render(write_still=True); O[y0 + s:y0 + s + L, c * s:c * s + s] = load(sc.render.filepath); bpy.data.objects.remove(o)
import os; os.remove(a[0] + ".kopf.png"); j = bpy.data.images.new("o", O.shape[1], O.shape[0]); j.pixels.foreach_set(np.concatenate([O, np.ones(O.shape[:2] + (1,), np.float32)], -1).ravel().astype(np.float32)); j.filepath_raw = a[0]; j.file_format = "PNG"; j.save(); print("RESULT", O.shape)
