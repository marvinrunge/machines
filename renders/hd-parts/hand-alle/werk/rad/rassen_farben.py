"""What the races' painted pictures made of the red one's red, yellow and dark metal: dark, middle, light. rassen_farben.py -- <textures...>"""
import bpy, sys, numpy as np
T = "C:/Projekte/machines/renders/hd-parts/hand-alle/stufe/"; A = sys.argv[sys.argv.index("--") + 1:]; P = {}
def load(f):
    i = bpy.data.images.load(f); w, h = i.size; q = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(q); bpy.data.images.remove(i); return q.reshape(-1, 4)[::7, :3]
for t in A:
    r = load(T + t + "/albedo.jpg"); hi, lo = r.max(1), r.min(1); s = (hi - lo) / np.maximum(hi, .01); red = (s > .6) & (hi > .3) & (r[:, 1] < r[:, 0] * .42); yel = (s > .5) & (hi > .45) & (r[:, 1] > r[:, 0] * .55); met = (s < .15) & (hi < .5) & (hi > .12)
    for c in ("", "-blue", "-green", "-yellow"):
        q = load(T + t + f"/albedo{c}.jpg")
        for n, m in (("main", red), ("second", yel), ("metal", met)): P.setdefault((c or "-red", n), []).append(q[m])
for k, v in P.items():
    q = np.concatenate(v); L = q.mean(1); o = np.argsort(L); n = len(o); print("RESULT", *k, *[np.median(q[o[int(n * a):int(n * b)]], 0).round(3).tolist() for a, b in ((.05, .2), (.4, .6), (.85, .97))])
