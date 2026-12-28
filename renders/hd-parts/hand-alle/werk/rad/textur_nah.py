"""Textures side by side from near: textur_nah.py -- <out.png> <tile> <x,y,w in 0..1;...> <texture folder>[/map.jpg] ...      one row per texture, one column per window; prints how much the paint varies"""
import bpy, sys, numpy as np
o, tile, wins, *tex = sys.argv[sys.argv.index("--") + 1:]; tile = int(tile); wins = [tuple(map(float, w.split(","))) for w in wins.split(";")]; R = "C:/Projekte/machines/renders/hd-parts/hand-alle/stufe/"
rows = []
for t in tex:
    f = R + (t if t[-4:] in (".jpg", ".png") else t + "/albedo.jpg"); im = bpy.data.images.load(f); s = im.size[0]; a = np.empty(s * s * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(s, s, 4)[::-1, :, :3]; r = []
    for x, y, w in wins: n = int(w * s); q = a[int(y * s):int(y * s) + n, int(x * s):int(x * s) + n]; i = (np.arange(tile) * n / tile).astype(int); r.append(np.pad(q[i][:, i], ((0, 8), (0, 8), (0, 0)), constant_values=1))
    rows.append(np.concatenate(r, 1)); red = (a[..., 0] > .25) & (a[..., 1] < a[..., 0] * .55) & (a[..., 2] < a[..., 0] * .55); v = a[red]; L = v.mean(1)
    k = s // 64; m = red[:k * 64, :k * 64].reshape(64, k, 64, k).mean((1, 3)); g = np.where(red[..., None], a, 0)[:k * 64, :k * 64].reshape(64, k, 64, k, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None]; g = g[m > .8]; hue = (v[:, 1] - v[:, 2]) / (v[:, 0] - v.min(1) + 1e-3)
    print("RESULT", t, "red share", round(red.mean(), 2), "colour 5/50/95", np.percentile(v, [5, 50, 95], 0).round(2).tolist(), "fine spread", round(float(L.std() / L.mean()), 3), "broad spread", round(float((g.mean(1).std() / g.mean()) if len(g) else 0), 3), "hue spread", round(float(hue.std()), 3))
A = np.concatenate(rows)[::-1]; h, w = A.shape[:2]; p = np.ones((h, w, 4), np.float32); p[..., :3] = A; j = bpy.data.images.new("o", w, h); j.pixels.foreach_set(p.ravel()); j.filepath_raw = o; j.file_format = "PNG"; j.save()
