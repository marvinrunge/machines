"""What the hand-built Commander pieces share: the Knights' helpers (plane, window, wrap ...) and a main with this family's reach."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/rad", "C:/Projekte/machines/renders/hd-parts/hand-knights45"]
from kit45 import *
from turm_teile import ring
FAMILY = "hand-commander/"


def ons(p, q, r, y, z):
    """the point at (y, z) on the plane through three points"""
    p, q, r = map(V, (p, q, r)); n = (q - p).cross(r - p); return V((p.x - (n.y * (y - p.y) + n.z * (z - p.z)) / n.x, y, z))


def deep(k, F, a0, a1, b0, b1, n, h=.08, w=.04, mat="steel", frame="gun", upright=False, low=True, bars=False, field="hole"):
    """a window with a high frame, its bars deep inside"""
    k.rect(F, a0, a1, b0, b1, .012, field, h0=-.02, wh=.003, low=False)
    for x0, x1, y0, y1 in ((a0 - w, a1 + w, b0 - w, b0), (a0 - w, a1 + w, b1, b1 + w), (a0 - w, a0, b0, b1), (a1, a1 + w, b0, b1)): k.rect(F, x0, x1, y0, y1, h, frame, h0=-.02, wh=.008, low=low)
    p = ((a1 - a0) if upright else (b1 - b0)) / n
    for i in range(n):
        q = (a0 + p * (i + .20), a0 + p * (i + .80), b0, b1) if upright else (a0, a1, b0 + p * (i + .20), b0 + p * (i + .80)); k.rect(F, *q, h * .90 if bars else min(.044, h * .82), mat, h0=0, low=bars, wh=.008)


def band(k, O, stations, mat, wh=.010, **kw):
    """a ring round the x axis: stations (scale, x) from its inner back edge over the outside to its inner front edge"""
    k.loft([O(f, x) for f, x in stations], mat, cap0=False, cap1=False, wh=wh, **kw)


def grate(k, F, a, b, r, sx, n=16, bars=4):
    """the original's oval eye grille: a steel ring, light bars across a dark hole, all in the low mesh"""
    P = lambda q, h: [F(a + math.cos(2 * math.pi * i / n) * q, b + math.sin(2 * math.pi * i / n) * q * sx, h) for i in range(n)]
    k.loft([P(r, .02), P(r * .98, .105), P(r * .85, .105), P(r * .82, .050)], "steel", cap0=False, cap1=False, wh=.010); k.loft([P(r * .87, .02), P(r * .87, .064)], "hole", cap0=False, hide=range(n), wh=.003)
    for i in range(bars):
        y = (-1 + 2 * (i + .5) / bars) * .80; w = math.sqrt(.87 ** 2 - y * y) * r; t = .62 / bars; k.plate(F, [(a - w, b + (y - t) * r * sx), (a + w, b + (y - t) * r * sx), (a + w, b + (y + t) * r * sx), (a - w, b + (y + t) * r * sx)], .096, "steel", h0=.050, wh=.008)


def thorn(k, pts, th, mat):
    """a blade whose thickness (one value a corner) runs out to its point"""
    P = [V(p) for p in pts]; c = sum(P, V((0, 0, 0))) / len(P); n = V((0, 0, 0))
    for i, p in enumerate(P): n += (p - c).cross(P[(i + 1) % len(P)] - c)
    n.normalize(); k.loft([[p - n * t / 2 for p, t in zip(P, th)], [p + n * t / 2 for p, t in zip(P, th)]], mat, wh=.008)
