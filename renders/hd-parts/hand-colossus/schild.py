"""Pictures of any size as equal tiles, each with a line of text under it: schild.py -- <out.png> <columns> <tile px> <picture>[@x0:y0:x1:y1]=<text>...   (@: a part of it, from the top left)"""
import bpy, sys, os, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; c, s = int(a[1]), int(a[2]); L = [x.rsplit("=", 1) for x in a[3:]]; r = -(-len(L) // c); h_ = s // 11; O = np.ones((r * (s + h_), c * s, 3), np.float32)


def load(f, box=None):
    f, _, cut = f.partition("@"); i = bpy.data.images.load(f, check_existing=False); w, h = i.size
    if cut: x0, y0, x1, y1 = map(float, cut.split(":")); q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); bpy.data.images.remove(i); q = q.reshape(h, w, 4)[::-1][int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)][::-1]; h, w = q.shape[:2]; i = bpy.data.images.new("c", w, h); i.pixels.foreach_set(q.ravel())
    if box: m = box / max(w, h); i.scale(max(1, int(w * m)), max(1, int(h * m))); w, h = i.size
    q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); bpy.data.images.remove(i); return q.reshape(h, w, 4)[..., :3]


sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "FLAT"; sc.display.shading.color_type = "SINGLE"; sc.display.shading.single_color = (.02, .02, .02); sc.view_settings.view_transform = "Standard"
sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.use_nodes = False; sc.world.color = (1, 1, 1); sc.display.shading.background_type = "WORLD"; ca = bpy.data.cameras.new("c"); ca.type = "ORTHO"; ca.ortho_scale = 1; co = bpy.data.objects.new("c", ca); co.location = (0, 0, 5); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = s, h_, 100
t = bpy.data.curves.new("t", "FONT"); t.size = .052; t.align_x = t.align_y = "CENTER"; sc.collection.objects.link(bpy.data.objects.new("t", t))
for k, (f, w) in enumerate(L):
    q = load(f, s); h, b = q.shape[:2]; y0 = (r - 1 - k // c) * (s + h_); x0 = k % c * s; O[y0 + h_ + (s - h) // 2:][:h, x0 + (s - b) // 2:x0 + (s - b) // 2 + b] = q; t.body = w; sc.render.filepath = a[0] + ".t.png"; bpy.ops.render.render(write_still=True); O[y0:y0 + h_, x0:x0 + s] = load(a[0] + ".t.png")
os.remove(a[0] + ".t.png"); h, w = O.shape[:2]; j = bpy.data.images.new("o", w, h); j.pixels.foreach_set(np.concatenate([O, np.ones((h, w, 1), np.float32)], -1).ravel()); j.filepath_raw = a[0]; j.file_format = "PNG"; j.save(); print("RESULT", w, h)
