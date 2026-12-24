"""dunkel.py -- <texture> <bau folder> <json>: the last coat over the painted maps, for rooms as dark as the original's (user 2026-12-24: "Dunkler, wie Original"). Runs after lack (and weiss) and starts from what they wrote.
json: {"<tone>": [shade, wear, light, tint...]}   shade: times the mixed colour (sRGB); wear: times the wear field, which draws the bright edges; light: times the emission; tint: r, g, b for the fixed colours; "*": all tones not named"""
import bpy, json, os, sys, numpy as np
sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/rad", "C:/Projekte/machines/renders/hd-parts/bau-teile", "C:/Projekte/machines/renders/hd-parts/innen"]
from baukasten import IDS
from pnglesen import lesen
import zutaten
IDS = {**IDS, "screen": 11}
tex, bau, js = sys.argv[sys.argv.index("--") + 1:][:3]; T = f"C:/Projekte/machines/classic/meshy/textures/{tex}/"; q = json.loads(js); I = np.load(bau + "/karten.npz")["id"].astype(int); s = I.shape[0]
for _ in range(4):      # past the borders of every piece
    for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)): J = np.roll(I, d, ax); I = np.where((I < 0) & (J >= 0), J, I)
K = [np.ones((s, s), np.float32) for _ in range(3)]; tint = np.ones((s, s, 3), np.float32)
for name, k in IDS.items():
    v = q.get(name, q.get("*"))
    if v is None: continue
    m = I == k
    for a, x in zip(K, v): a[m] = x
    if len(v) > 3: tint[m] = v[3:6]
if "lamp_unten" in q: K[2][(I == IDS["lamp"]) & (np.load(bau + "/karten.npz")["wn"][..., 2] < -.5)] = q["lamp_unten"]      # ceiling lamps
L = lesen(T + "lack.png")[::-1].copy(); L[..., 1] *= K[0]; L[..., 3] *= K[1]; zutaten.png(T + "lack.png", L)
O = I; f = lesen(T + "fest.png")[::-1].copy(); k = s // f.shape[0]; t = tint.reshape(f.shape[0], k, f.shape[1], k, 3).mean((1, 3)); f[..., :3] *= t; zutaten.png(T + "fest.png", f[..., :3])
if os.path.exists(T + "emission.png"):
    im = bpy.data.images.load(T + "emission.png"); a = np.empty(s * s * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(s, s, 4); a[..., :3] *= K[2][..., None]; im.pixels.foreach_set(a.ravel()); im.filepath_raw = T + "emission.png"; im.file_format = "PNG"; im.save()
print("RESULT darker", tex, "shade", round(float(L[..., 1][O >= 0].mean()), 3))
