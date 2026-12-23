"""What the Knight 3's pieces share; the diamond hip, windows and planes come from the Knights 4 and 5 (hand-knights45/kit45.py)."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/rad", "C:/Projekte/machines/renders/hd-parts/hand-knights45"]
from kit45 import *
FAMILY = "hand-knight3/"


def rx(k, x0, x1, prof, f=(1, 1), c=(0, 0)):
    """two rings of an outline (y, z) at x0 and x1, scaled round c"""
    return [[V((x, c[0] + (y - c[0]) * s, c[1] + (z - c[1]) * s)) for y, z in prof] for x, s in ((x0, f[0]), (x1, f[1]))]


def cut(y0, y1, z0, z1, c): return [(y0 + c, z0), (y1 - c, z0), (y1, z0 + c), (y1, z1 - c), (y1 - c, z1), (y0 + c, z1), (y0, z1 - c), (y0, z0 + c)]      # sides: 0 below, 2 y+, 4 above, 6 y-


def bars(k, F, P, n, h, h0, mat="steel", low=None, share=.55):
    """n bars across the quad P, from its side a-d to b-c"""
    a, b, c, d = [V((*p, 0)) for p in P]
    for i in range(n):
        t0, t1 = (i + .5 - share / 2) / n, (i + .5 + share / 2) / n; l = [a.lerp(d, t0), b.lerp(c, t0), b.lerp(c, t1), a.lerp(d, t1)]
        k.plate(F, [(p.x, p.y) for p in l], h, mat, h0=h0, taper=.006, wh=.008, low=i % 2 == 0 if low is None else low)
