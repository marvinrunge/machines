"""The hull's lamps only: where two other paints meet, their mean reads as a lamp in the maps and glows as a dotted orange line; taken out after every "lack". In Blender: lampen.py"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import bpy, numpy as np
import baukasten as B
from zutaten import png
D = "C:/Projekte/machines/renders/hd-parts/hand-knight3/rumpf/bau/"; T = "C:/Projekte/machines/classic/meshy/textures/aggressor-3-knight-hand/"


def load(f, c):
    i = bpy.data.images.load(T + f); i.colorspace_settings.name = c; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(h, w, 4)[..., :3]


def grow(q, n, f=np.logical_or):
    for _ in range(n): q = f(f(f(f(q, np.roll(q, 1, 0)), np.roll(q, -1, 0)), np.roll(q, 1, 1)), np.roll(q, -1, 1))
    return q


I = np.load(D + "karten.npz")["id"].astype(int); L = I == B.IDS["lamp"]; n = 2 if I.shape[0] < 2000 else 4; lit = grow(grow(L, n, np.logical_and), n + 1) & L; near = grow(lit, 5); stray = grow(L & ~lit, 2) & ~near
E = load("emission.png", "sRGB"); k = I.shape[0] // E.shape[0]; small = lambda q, k: q.reshape(q.shape[0] // k, k, q.shape[1] // k, k).any((1, 3)) if k > 1 else q
E[~small(near, k)] = 0; png(T + "emission.png", E); A = load("albedo.jpg", "sRGB"); k = I.shape[0] // A.shape[0]; A = B.fill(A, ~small(stray, k)); o = np.ones((*A.shape[:2], 4), np.float32); o[..., :3] = np.clip(A, 0, 1)
j = bpy.data.images.new("a", A.shape[1], A.shape[0]); j.pixels.foreach_set(o.ravel()); j.filepath_raw = T + "albedo.jpg"; j.file_format = "JPEG"; j.save(quality=93)
F = load("fest.png", "sRGB"); q = small(stray, I.shape[0] // F.shape[0]) & (np.abs(F - np.array((.40, .13, .01))).max(-1) < .15); F[q] = (.10, .10, .105); png(T + "fest.png", F); print("RESULT lamps", int(lit.sum()), "stray", int(stray.sum()), int(q.sum()))
