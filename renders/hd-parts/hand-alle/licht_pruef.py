"""in Blender: light of every staged texture against the one in place: lit texels and mean colour. licht_pruef.py -- <texture>...|alle"""
import bpy, os, sys, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; R = "C:/Projekte/machines/"; S = R + "renders/hd-parts/hand-alle/stufe/"; X = R + "classic/meshy/textures/"
def get(f):
    if not os.path.exists(f): return None
    j = bpy.data.images.load(f); j.colorspace_settings.name = "Non-Color"; w, h = j.size; a = np.empty(w * h * 4, np.float32); j.pixels.foreach_get(a); bpy.data.images.remove(j); return a.reshape(h, w, 4)[..., :3]
def say(a):
    if a is None: return "no file"
    m = a.max(-1) > .1; return f"lit {int(m.sum() * (2048 / a.shape[0]) ** 2):7d} colour {a[m].mean(0).round(2).tolist() if m.any() else '-'}"
for t in sorted(os.listdir(S)) if A == ["alle"] else A:
    o, n = get(X + t + "/emission.png"), get(S + t + "/emission.png"); x = ""
    if o is not None and n is not None and o.shape == n.shape: a, b = o.max(-1) > .1, n.max(-1) > .1; x = f"| lost {int((a & ~b).sum())} gained {int((b & ~a).sum())}"
    A1, A2 = get(X + t + "/albedo.jpg"), get(S + t + "/albedo.jpg"); d = np.abs(A1 - A2).mean(-1) if A1 is not None and A1.shape == A2.shape else np.zeros(1); print("RESULT", t.ljust(44), say(o), "->", say(n), x, "| paint changed in", round(float((d > .08).mean()) * 100, 1), "%")
