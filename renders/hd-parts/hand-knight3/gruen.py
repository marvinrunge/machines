"""The plasma cannon's core green instead of the lamps' orange, with streams running to the mouth; after every "lack". In Blender: gruen.py"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
import bpy, numpy as np
import baukasten as B
from lack import noise
from zutaten import png
D = "C:/Projekte/machines/renders/hd-parts/hand-knight3/plasma/bau/"; T = "C:/Projekte/machines/classic/meshy/textures/plasma-cannon1-hand/"


def load(f, c):
    i = bpy.data.images.load(T + f); i.colorspace_settings.name = c; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(h, w, 4)[..., :3]


def save(a, f, jpg=False):
    h, w = a.shape[:2]; o = np.ones((h, w, 4), np.float32); o[..., :3] = np.clip(a, 0, 1); j = bpy.data.images.new(f, w, h); j.pixels.foreach_set(o.ravel()); j.filepath_raw = T + f; j.file_format = "JPEG" if jpg else "PNG"; j.save(quality=93)


def opened(q):
    """without the thin lines between two other paints, whose mean reads as a lamp"""
    r = q
    for f, n in ((np.logical_and, 3), (np.logical_or, 5)):
        for _ in range(n): r = f(f(f(f(r, np.roll(r, 1, 0)), np.roll(r, -1, 0)), np.roll(r, 1, 1)), np.roll(r, -1, 1))
    return r & q


z = np.load(D + "karten.npz"); I = z["id"].astype(int); lit = opened(I == B.IDS["lamp"]); P = z["p"].astype(np.float32)[lit]; s = I.shape[0]
ev = lambda q: np.interp(q, np.percentile(q[::17], np.arange(0, 101, 4)), np.linspace(0, 1, 26)); ss = B.ss
wave = ev(noise(P, 1.3, 3, oct=2)); stream = ev(noise(P + .12 * np.sin(P[:, :1] * 3), 5., 7, stretch=(.13, 1, 1), oct=3)); fine = ev(noise(P, 16., 11, stretch=(.07, 1, 1), oct=2))
edge = ss(.35, 1., z["ao"].astype(np.float32)[lit])      # darker where it goes under the jaws
v = np.clip(.46 + .16 * wave + .36 * stream + .18 * (fine - .5), 0, 1) * (.35 + .65 * edge); hot = ss(.80, .99, .6 * stream + .4 * fine) * edge
dark, base, light = (np.array(c, np.float32) for c in ((.03, .30, .02), (.20, .88, .10), (.55, 1., .36))); a = v[:, None]; c = np.where(a < .55, dark + (base - dark) * a / .55, base + (light - base) * (a - .55) / .45); c = c + (np.array((.84, 1., .70)) - c) * hot[:, None] * .7
E = np.zeros((s, s, 3), np.float32); E[lit] = c; near = lit.copy()
for _ in range(4): near |= np.roll(near, 1, 0) | np.roll(near, -1, 0) | np.roll(near, 1, 1) | np.roll(near, -1, 1)
G = B.fill(E, lit); save(np.where(near[..., None], G, 0), "emission.png")
A = load("albedo.jpg", "sRGB"); g = np.array((.06, .26, .04), np.float32); A[near] = g; save(A, "albedo.jpg", True)
F = load("fest.png", "sRGB"); k = s // F.shape[0]; n = near.reshape(F.shape[0], k, F.shape[1], k).any((1, 3)); orange = np.abs(F - np.array((.40, .13, .01))).max(-1) < .12; F[orange & ~n] = (.10, .10, .105); F[n] = g; png(T + "fest.png", F); print("RESULT green", round(float(lit.mean()), 3), c.mean(0).round(2))
