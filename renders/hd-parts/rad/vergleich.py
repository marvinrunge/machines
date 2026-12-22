"""Labelled comparison: rows of views, columns of variants, white margins cut the same for a row. vergleich.py -- <out> <tile> <views,> <prefix-level=label>..."""
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; P = "C:/Projekte/machines/renders/hd-parts/rad/bild/"; s = int(a[1]); V = a[2].split(","); C = [x.split("=") for x in a[3:]]; rows = []
def load(f):
    i = bpy.data.images.load(f); w, h = i.size; q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); bpy.data.images.remove(i); return q.reshape(h, w, 4)[..., :3]
def fit(q, s):
    h, w = q.shape[:2]; m = s / max(h, w); i = bpy.data.images.new("t", w, h, float_buffer=True); i.pixels.foreach_set(np.concatenate([q, np.ones((h, w, 1), np.float32)], -1).ravel()); i.scale(int(w * m), int(h * m)); w, h = i.size; o = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(o); bpy.data.images.remove(i); return o.reshape(h, w, 4)[..., :3]
for v in V:
    I = [load(P + c[0] + "-" + v + ".png") for c in C]; b = np.zeros(I[0].shape[:2], bool)
    for q in I: b |= q.min(-1) < .9
    y, x = np.where(b.any(1))[0], np.where(b.any(0))[0]; T = [fit(q[y[0]:y[-1] + 1, x[0]:x[-1] + 1], s - 60) for q in I]; H = T[0].shape[0] + 40; r = np.ones((H, s * len(C), 3), np.float32)
    for k, t in enumerate(T): r[20:20 + t.shape[0], k * s + (s - t.shape[1]) // 2:][:, :t.shape[1]] = t
    rows.append(r)
sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "FLAT"; sc.display.shading.color_type = "SINGLE"; sc.display.shading.single_color = (.05, .05, .05); sc.world.use_nodes = False; sc.world.color = (1, 1, 1); sc.view_settings.view_transform = "Standard"; sc.display.shading.background_type = "WORLD"
ca = bpy.data.cameras.new("c"); ca.type = "ORTHO"; ca.ortho_scale = len(C); co = bpy.data.objects.new("c", ca); co.location = (len(C) / 2, 0, 5); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x = s * len(C); sc.render.resolution_y = 110
for k, c in enumerate(C):
    t = bpy.data.curves.new("t", "FONT"); t.body = c[1]; t.size = .075; t.align_x = "CENTER"; t.align_y = "CENTER"; o = bpy.data.objects.new("t", t); o.location = (k + .5, 0, 0); sc.collection.objects.link(o)
sc.render.filepath = a[0] + ".kopf.png"; bpy.ops.render.render(write_still=True); O = np.concatenate([load(a[0] + ".kopf.png")[None][0]] * 1 + [], 0); O = np.concatenate(rows[::-1] + [O], 0)
h, w = O.shape[:2]; j = bpy.data.images.new("o", w, h); j.pixels.foreach_set(np.concatenate([O, np.ones((h, w, 1), np.float32)], -1).ravel()); j.filepath_raw = a[0]; j.file_format = "PNG"; j.save(); print("RESULT", w, h)
