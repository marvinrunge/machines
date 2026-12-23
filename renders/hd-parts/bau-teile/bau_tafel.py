"""Labelled sheet of pictures, each cut to what it shows and fitted into its tile: bau_tafel.py -- <list.json>
{"aus": "<out.png>", "spalten": 5, "breite": 1400, "hoehe": 1100, "bilder": [["<label>", "<png>"(, [x0, y0, x1, y1] as shares, from the top left)], ...]}   paths below renders/hd-parts; nothing larger than 8000 px"""
import bpy, sys, json, numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"; q = json.load(open(sys.argv[sys.argv.index("--") + 1], encoding="utf8")); c, w, h, L = q["spalten"], q["breite"], q["hoehe"], q["bilder"]; r = -(-len(L) // c); top = 70; O = np.ones((r * h, c * w, 3), np.float32); assert max(O.shape) <= 8000, O.shape


def text(s):
    """a line of text as a mask, drawn by Blender itself"""
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; t = bpy.data.curves.new("t", "FONT"); t.body = s; t.size = 1; o = bpy.data.objects.new("t", t); sc.collection.objects.link(o); m = bpy.data.materials.get("w") or bpy.data.materials.new("w"); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); e = N.new("ShaderNodeEmission"); m.node_tree.links.new(e.outputs[0], N.new("ShaderNodeOutputMaterial").inputs[0]); t.materials.append(m)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; W = w - 20; cam.data.ortho_scale = W / 44; cam.location = (W / 88, .3, 5); sc.render.resolution_x, sc.render.resolution_y = W, 60; sc.render.film_transparent = True; sc.render.engine = "CYCLES"; sc.cycles.samples = 8; sc.cycles.device = "CPU"; sc.render.filepath = bpy.app.tempdir + "t.png"; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(sc.render.filepath, check_existing=False); a = np.empty(W * 60 * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(60, W, 4)[..., 3]


for k, (lab, f, *cut) in enumerate(L):
    i = bpy.data.images.load(H + f, check_existing=False); W, Hh = i.size; a = np.empty(W * Hh * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(Hh, W, 4); a = a[..., :3] * a[..., 3:] + 1 - a[..., 3:]
    if cut: x0, y0, x1, y1 = cut[0]; a = a[int((1 - y1) * Hh):int((1 - y0) * Hh), int(x0 * W):int(x1 * W)]
    m = (a < .97).any(-1); ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]; a = a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; s = min((w - 30) / a.shape[1], (h - top - 20) / a.shape[0], 1.6); n = (max(1, int(a.shape[1] * s)), max(1, int(a.shape[0] * s)))
    j = bpy.data.images.new("z", a.shape[1], a.shape[0]); b = np.ones((*a.shape[:2], 4), np.float32); b[..., :3] = a; j.pixels.foreach_set(b.ravel()); j.scale(*n); b = np.empty(n[0] * n[1] * 4, np.float32); j.pixels.foreach_get(b); b = b.reshape(n[1], n[0], 4)[..., :3]
    y, x = (r - 1 - k // c) * h, k % c * w; yy, xx = y + (h - top - n[1]) // 2, x + (w - n[0]) // 2; O[yy:yy + n[1], xx:xx + n[0]] = b; t = text(lab)[..., None]; O[y + h - 64:y + h - 4, x + 10:x + 10 + t.shape[1]] = O[y + h - 64:y + h - 4, x + 10:x + 10 + t.shape[1]] * (1 - t) + .08 * t; bpy.data.images.remove(i); bpy.data.images.remove(j)
o = bpy.data.images.new("o", O.shape[1], O.shape[0]); o.pixels.foreach_set(np.concatenate([O, np.ones((*O.shape[:2], 1), np.float32)], -1).ravel()); o.filepath_raw = H + q["aus"]; o.file_format = "PNG"; o.save(); print("RESULT sheet", H + q["aus"], O.shape[1], "x", O.shape[0])
